import { useState, useMemo, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useInView } from 'react-intersection-observer';
import { usePerson1, usePerson2, useSectionConfig } from '../context/ConfigContext';
import images from '../data/images.json';
import stickerList from '../data/stickers.json';
import './PhotoGallery.css';

const webFormats = ['jpeg', 'jpg', 'png', 'gif', 'webp'];
const stickerSet = new Set(stickerList);

// Sample photos evenly across the year
const samplePhotosAcrossYear = (photos, targetCount) => {
  if (photos.length <= targetCount) return photos;

  // Group photos by month
  const byMonth = {};
  photos.forEach(photo => {
    const date = new Date(photo.date);
    const monthKey = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}`;
    if (!byMonth[monthKey]) byMonth[monthKey] = [];
    byMonth[monthKey].push(photo);
  });

  const months = Object.keys(byMonth).sort();
  const photosPerMonth = Math.ceil(targetCount / months.length);
  const sampled = [];

  // Take evenly distributed photos from each month
  months.forEach(month => {
    const monthPhotos = byMonth[month];
    if (monthPhotos.length <= photosPerMonth) {
      sampled.push(...monthPhotos);
    } else {
      // Sample evenly within the month
      const step = monthPhotos.length / photosPerMonth;
      for (let i = 0; i < photosPerMonth && sampled.length < targetCount; i++) {
        const idx = Math.floor(i * step);
        sampled.push(monthPhotos[idx]);
      }
    }
  });

  // If we still need more, fill from remaining
  if (sampled.length < targetCount) {
    const sampledSet = new Set(sampled.map(p => p.filename));
    for (const photo of photos) {
      if (!sampledSet.has(photo.filename)) {
        sampled.push(photo);
        if (sampled.length >= targetCount) break;
      }
    }
  }

  // Sort by date for display
  return sampled.sort((a, b) => new Date(a.date) - new Date(b.date)).slice(0, targetCount);
};

const PhotoCard = ({ image, index, onClick, person1, person2 }) => {
  const { ref, inView } = useInView({ triggerOnce: true, threshold: 0.1 });
  const [loaded, setLoaded] = useState(false);
  const [error, setError] = useState(false);

  if (error) return null;

  // Determine sender
  const isPerson1 = image.sender === 'You' || image.sender === person1.name;
  const senderName = isPerson1 ? person1.name : person2.name;
  const senderClass = isPerson1 ? 'person1' : 'person2';

  return (
    <motion.div
      ref={ref}
      className="photo-card"
      initial={{ opacity: 0, scale: 0.8 }}
      animate={inView ? { opacity: 1, scale: 1 } : {}}
      transition={{ duration: 0.4, delay: (index % 12) * 0.05 }}
      onClick={() => onClick(image)}
      whileHover={{ scale: 1.05, zIndex: 10 }}
    >
      {!loaded && <div className="photo-placeholder" />}
      <img
        src={`/images/${image.filename}`}
        alt={`Shared on ${image.date}`}
        loading="lazy"
        onLoad={() => setLoaded(true)}
        onError={() => setError(true)}
        style={{ opacity: loaded ? 1 : 0 }}
      />
      <div className="photo-overlay">
        <span className={`photo-sender ${senderClass}`}>
          {senderName}
        </span>
      </div>
    </motion.div>
  );
};

const Lightbox = ({ image, onClose, person1, person2 }) => {
  const [loaded, setLoaded] = useState(false);

  useEffect(() => {
    if (image) {
      document.body.style.overflow = 'hidden';
      setLoaded(false); // Reset loading state for new image
      return () => { document.body.style.overflow = ''; };
    }
  }, [image]);

  if (!image) return null;

  // Determine sender
  const isPerson1 = image.sender === 'You' || image.sender === person1.name;
  const senderName = isPerson1 ? person1.name : person2.name;
  const senderClass = isPerson1 ? 'person1' : 'person2';

  return (
    <motion.div
      key="lightbox-overlay"
      className="lightbox"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      onClick={onClose}
    >
      <motion.div
        key={image.filename}
        className="lightbox-content"
        initial={{ scale: 0.8, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        exit={{ scale: 0.8, opacity: 0 }}
        onClick={(e) => e.stopPropagation()}
      >
        {!loaded && <div className="lightbox-placeholder" />}
        <img
          src={`/images/${image.filename}`}
          alt={`Shared on ${image.date}`}
          onLoad={() => setLoaded(true)}
          style={{ opacity: loaded ? 1 : 0 }}
        />
        <div className="lightbox-info">
          <span className={`lightbox-sender ${senderClass}`}>
            {senderName}
          </span>
          <span className="lightbox-date">
            {new Date(image.date).toLocaleDateString('en-US', {
              month: 'long',
              day: 'numeric',
              year: 'numeric',
            })}
          </span>
        </div>
        <button className="lightbox-close" onClick={onClose}>
          &times;
        </button>
      </motion.div>
    </motion.div>
  );
};

const PhotoGallery = () => {
  const person1 = usePerson1();
  const person2 = usePerson2();
  const sectionConfig = useSectionConfig('photo_gallery');
  const [selectedImage, setSelectedImage] = useState(null);

  // Get max photos from config, default to 48
  const maxPhotos = sectionConfig.max_photos || 48;

  // Filter and sample photos
  const displayPhotos = useMemo(() => {
    // Filter for web-displayable formats and exclude stickers
    const webImages = images.images.filter((img) => {
      const ext = img.filename.split('.').pop().toLowerCase();
      const isWebFormat = webFormats.includes(ext);
      const isSticker = stickerSet.has(img.filename);
      return isWebFormat && !isSticker;
    });

    // Sample photos evenly across the year
    return samplePhotosAcrossYear(webImages, maxPhotos);
  }, [maxPhotos]);

  // Count totals (excluding stickers)
  const nonStickerImages = useMemo(() =>
    images.images.filter(img => !stickerSet.has(img.filename)),
    []
  );
  const person1Count = nonStickerImages.filter((i) => i.sender === 'You' || i.sender === person1.name).length;
  const person2Count = nonStickerImages.filter((i) => i.sender === person2.name).length;

  return (
    <section className="photo-gallery section">
      <motion.h2
        className="section-title"
        initial={{ opacity: 0, y: 30 }}
        whileInView={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8 }}
        viewport={{ once: true }}
      >
        Captured Moments
      </motion.h2>

      <motion.div
        className="gallery-stats"
        initial={{ opacity: 0 }}
        whileInView={{ opacity: 1 }}
        transition={{ duration: 0.8, delay: 0.2 }}
        viewport={{ once: true }}
      >
        <div className="gallery-stat">
          <span className="stat-number">{nonStickerImages.length.toLocaleString()}</span>
          <span className="stat-label">Photos Shared</span>
        </div>
        <div className="gallery-stat">
          <span className="stat-number person1">{person1Count.toLocaleString()}</span>
          <span className="stat-label">From {person1.name}</span>
        </div>
        <div className="gallery-stat">
          <span className="stat-number person2">{person2Count.toLocaleString()}</span>
          <span className="stat-label">From {person2.name}</span>
        </div>
      </motion.div>

      <div className="photo-grid">
        {displayPhotos.map((image, idx) => (
          <PhotoCard key={image.filename} image={image} index={idx} onClick={setSelectedImage} person1={person1} person2={person2} />
        ))}
      </div>

      <AnimatePresence>
        {selectedImage && (
          <Lightbox image={selectedImage} onClose={() => setSelectedImage(null)} person1={person1} person2={person2} />
        )}
      </AnimatePresence>
    </section>
  );
};

export default PhotoGallery;
