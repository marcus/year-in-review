import { useState, useMemo, useEffect, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import stickerList from '../../data/stickers.json';
import './MonthPhotoGrid.css';

const stickerSet = new Set(stickerList);

const MonthPhotoGrid = ({ photos, maxDisplay = 30 }) => {
  const [selectedIndex, setSelectedIndex] = useState(null);
  const [imageError, setImageError] = useState(new Set());

  // Filter out stickers
  const filteredPhotos = useMemo(() => {
    if (!photos) return [];
    return photos.filter(p => !stickerSet.has(p.filename));
  }, [photos]);

  const selectedPhoto = selectedIndex !== null ? filteredPhotos[selectedIndex] : null;

  const closeLightbox = useCallback(() => setSelectedIndex(null), []);

  const goToPrev = useCallback(() => {
    setSelectedIndex(i => (i > 0 ? i - 1 : filteredPhotos.length - 1));
  }, [filteredPhotos.length]);

  const goToNext = useCallback(() => {
    setSelectedIndex(i => (i < filteredPhotos.length - 1 ? i + 1 : 0));
  }, [filteredPhotos.length]);

  // Keyboard navigation when lightbox is open
  useEffect(() => {
    if (selectedIndex === null) return;

    const handleKeyDown = (e) => {
      e.stopPropagation();
      if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') {
        e.preventDefault();
        goToPrev();
      } else if (e.key === 'ArrowRight' || e.key === 'ArrowDown') {
        e.preventDefault();
        goToNext();
      } else if (e.key === 'Escape') {
        e.preventDefault();
        closeLightbox();
      }
    };

    window.addEventListener('keydown', handleKeyDown, true);
    return () => window.removeEventListener('keydown', handleKeyDown, true);
  }, [selectedIndex, goToPrev, goToNext, closeLightbox]);

  if (filteredPhotos.length === 0) {
    return null;
  }

  const displayPhotos = filteredPhotos.slice(0, maxDisplay);
  const hasMore = filteredPhotos.length > maxDisplay;

  const handleImageError = (filename) => {
    setImageError(prev => new Set([...prev, filename]));
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric'
    });
  };

  return (
    <div className="month-photo-grid-container">
      <div className="month-photo-grid">
        {displayPhotos.map((photo, index) => {
          const imagePath = `/images/${photo.filename}`;
          const hasError = imageError.has(photo.filename);

          if (hasError) return null;

          return (
            <motion.div
              key={`${photo.filename}-${index}`}
              className="photo-grid-item"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{
                duration: 0.5,
                delay: index * 0.03,
                ease: [0.25, 0.1, 0.25, 1]
              }}
              onClick={() => setSelectedIndex(index)}
            >
              <img
                src={imagePath}
                alt={photo.caption || `Photo from ${formatDate(photo.date)}`}
                onError={() => handleImageError(photo.filename)}
              />
              <div className="photo-overlay">
                <div className="photo-info">
                  {photo.caption && (
                    <p className="photo-caption">{photo.caption}</p>
                  )}
                  <p className="photo-meta">
                    <span className="photo-date">{formatDate(photo.date)}</span>
                    {photo.sender && (
                      <>
                        <span className="photo-divider">•</span>
                        <span className="photo-sender">{photo.sender}</span>
                      </>
                    )}
                  </p>
                </div>
              </div>
            </motion.div>
          );
        })}
      </div>

      {hasMore && (
        <motion.div
          className="view-all-photos"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: displayPhotos.length * 0.03 + 0.2 }}
        >
          <p>+ {filteredPhotos.length - maxDisplay} more photo{filteredPhotos.length - maxDisplay !== 1 ? 's' : ''}</p>
        </motion.div>
      )}

      {/* Lightbox Modal */}
      <AnimatePresence>
        {selectedPhoto && (
          <motion.div
            className="photo-lightbox"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.3 }}
            onClick={closeLightbox}
          >
            {/* Previous button */}
            <button
              className="lightbox-nav lightbox-prev"
              onClick={(e) => { e.stopPropagation(); goToPrev(); }}
              aria-label="Previous photo"
            >
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M15 18l-6-6 6-6" />
              </svg>
            </button>

            {/* Next button */}
            <button
              className="lightbox-nav lightbox-next"
              onClick={(e) => { e.stopPropagation(); goToNext(); }}
              aria-label="Next photo"
            >
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M9 18l6-6-6-6" />
              </svg>
            </button>

            <motion.div
              className="lightbox-content"
              initial={{ scale: 0.9, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0.9, opacity: 0 }}
              transition={{ duration: 0.3, ease: [0.25, 0.1, 0.25, 1] }}
              onClick={(e) => e.stopPropagation()}
            >
              <button
                className="lightbox-close"
                onClick={closeLightbox}
                aria-label="Close lightbox"
              >
                ×
              </button>

              {/* Click zones for navigation */}
              <div className="lightbox-image-container">
                <div className="lightbox-click-zone lightbox-click-prev" onClick={goToPrev} />
                <img
                  src={`/images/${selectedPhoto.filename}`}
                  alt={selectedPhoto.caption || `Photo from ${formatDate(selectedPhoto.date)}`}
                />
                <div className="lightbox-click-zone lightbox-click-next" onClick={goToNext} />
              </div>

              <div className="lightbox-info">
                <p className="lightbox-counter">
                  {selectedIndex + 1} / {filteredPhotos.length}
                </p>
                {selectedPhoto.caption && (
                  <p className="lightbox-caption">{selectedPhoto.caption}</p>
                )}
                <p className="lightbox-meta">
                  <span>{formatDate(selectedPhoto.date)}</span>
                  {selectedPhoto.sender && (
                    <>
                      <span className="lightbox-divider">•</span>
                      <span>{selectedPhoto.sender}</span>
                    </>
                  )}
                </p>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};

export default MonthPhotoGrid;
