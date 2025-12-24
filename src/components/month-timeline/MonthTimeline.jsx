import React, { useState, useEffect, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useSectionConfig } from '../../context/ConfigContext';
import QuoteBubble from './QuoteBubble';
import PoemCard from './PoemCard';
import MilestoneItem from './MilestoneItem';
import MonthPhotoGrid from './MonthPhotoGrid';
import MonthSongList from './MonthSongList';
import './MonthTimeline.css';

// Import all month data
import jan from '../../data/months/2025-01.json';
import feb from '../../data/months/2025-02.json';
import mar from '../../data/months/2025-03.json';
import apr from '../../data/months/2025-04.json';
import may from '../../data/months/2025-05.json';
import jun from '../../data/months/2025-06.json';
import jul from '../../data/months/2025-07.json';
import aug from '../../data/months/2025-08.json';
import sep from '../../data/months/2025-09.json';
import oct from '../../data/months/2025-10.json';
import nov from '../../data/months/2025-11.json';
import dec from '../../data/months/2025-12.json';

const months = [jan, feb, mar, apr, may, jun, jul, aug, sep, oct, nov, dec];

const MonthTimeline = () => {
  const sectionConfig = useSectionConfig('timeline');
  const [currentIndex, setCurrentIndex] = useState(0);
  const [direction, setDirection] = useState(0);
  const currentMonth = months[currentIndex];

  const goToMonth = useCallback((index) => {
    if (index < 0 || index >= months.length) return;
    setDirection(index > currentIndex ? 1 : -1);
    setCurrentIndex(index);
  }, [currentIndex]);

  const goNext = useCallback(() => {
    if (currentIndex < months.length - 1) {
      setDirection(1);
      setCurrentIndex(i => i + 1);
    }
  }, [currentIndex]);

  const goPrev = useCallback(() => {
    if (currentIndex > 0) {
      setDirection(-1);
      setCurrentIndex(i => i - 1);
    }
  }, [currentIndex]);

  // Keyboard navigation
  useEffect(() => {
    const handleKeyDown = (e) => {
      if (e.key === 'ArrowRight' || e.key === 'ArrowDown') {
        goNext();
      } else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') {
        goPrev();
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [goNext, goPrev]);

  const slideVariants = {
    enter: (direction) => ({
      x: direction > 0 ? 300 : -300,
      opacity: 0
    }),
    center: {
      x: 0,
      opacity: 1
    },
    exit: (direction) => ({
      x: direction < 0 ? 300 : -300,
      opacity: 0
    })
  };

  return (
    <section className="month-timeline section">
      <motion.h2
        className="section-title"
        initial={{ opacity: 0, y: 30 }}
        whileInView={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8 }}
        viewport={{ once: true }}
      >
        Our Year Together
      </motion.h2>

      <div className="month-timeline-container">
        {/* Navigation Arrows */}
        <button
          className="month-nav month-nav-prev"
          onClick={goPrev}
          disabled={currentIndex === 0}
          aria-label="Previous month"
        >
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <path d="M15 18l-6-6 6-6" />
          </svg>
        </button>

        <button
          className="month-nav month-nav-next"
          onClick={goNext}
          disabled={currentIndex === months.length - 1}
          aria-label="Next month"
        >
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <path d="M9 18l6-6-6-6" />
          </svg>
        </button>

        {/* Month Content */}
        <div className="month-content-wrapper">
          <AnimatePresence mode="wait" custom={direction}>
            <motion.div
              key={currentMonth.month}
              className="month-content"
              custom={direction}
              variants={slideVariants}
              initial="enter"
              animate="center"
              exit="exit"
              transition={{ type: 'spring', stiffness: 300, damping: 30 }}
            >
              {/* Month Header */}
              <div className="month-header">
                <span className="month-theme">{currentMonth.theme}</span>
                <h3 className="month-title">{currentMonth.title}</h3>
                {currentMonth.subtitle && (
                  <span className="month-subtitle">{currentMonth.subtitle}</span>
                )}
              </div>

              {/* Stats Bar */}
              <div className="month-stats-bar">
                <div className="month-stat">
                  <span className="stat-value">{currentMonth.stats.message_count.toLocaleString()}</span>
                  <span className="stat-label">messages</span>
                </div>
                <div className="month-stat">
                  <span className="stat-value">{currentMonth.stats.voice_memos}</span>
                  <span className="stat-label">voice memos</span>
                </div>
                <div className="month-stat">
                  <span className="stat-value">{currentMonth.stats.songs_shared}</span>
                  <span className="stat-label">songs</span>
                </div>
                <div className="month-stat">
                  <span className="stat-value">{currentMonth.stats.photos_shared}</span>
                  <span className="stat-label">photos</span>
                </div>
              </div>

              {/* Summary */}
              <div className="month-summary">
                {currentMonth.summary.split('\n\n').map((para, i) => (
                  <p key={i}>{para}</p>
                ))}
              </div>

              {/* Milestones */}
              {currentMonth.milestones?.length > 0 && (
                <div className="month-section">
                  <h4 className="month-section-title">Milestones</h4>
                  <div className="milestones-list">
                    {currentMonth.milestones.map((milestone, i) => (
                      <MilestoneItem key={i} milestone={milestone} index={i} />
                    ))}
                  </div>
                </div>
              )}

              {/* Quotes */}
              {currentMonth.quotes?.length > 0 && (
                <div className="month-section">
                  <h4 className="month-section-title">Words We Shared</h4>
                  <div className="quotes-list">
                    {currentMonth.quotes.map((quote, i) => (
                      <QuoteBubble key={i} quote={quote} index={i} />
                    ))}
                  </div>
                </div>
              )}

              {/* Poems */}
              {currentMonth.poems?.length > 0 && (
                <div className="month-section">
                  <h4 className="month-section-title">Poetry</h4>
                  <div className="poems-list">
                    {currentMonth.poems.map((poem, i) => (
                      <PoemCard key={i} poem={poem} index={i} />
                    ))}
                  </div>
                </div>
              )}

              {/* Songs */}
              {currentMonth.songs?.length > 0 && (
                <div className="month-section">
                  <h4 className="month-section-title">Our Soundtrack</h4>
                  <MonthSongList songs={currentMonth.songs} />
                </div>
              )}

              {/* Photos */}
              {currentMonth.photos?.length > 0 && (
                <div className="month-section">
                  <h4 className="month-section-title">Moments Captured</h4>
                  <MonthPhotoGrid photos={currentMonth.photos} />
                </div>
              )}

              {/* Top Emojis */}
              {currentMonth.top_emojis?.length > 0 && (
                <div className="month-emojis">
                  <span className="emojis-label">Top emojis:</span>
                  {currentMonth.top_emojis.map((e, i) => (
                    <span key={i} className="emoji-item" title={`Used ${e.count} times`}>
                      {e.emoji}
                    </span>
                  ))}
                </div>
              )}
            </motion.div>
          </AnimatePresence>
        </div>

        {/* Month Selector Dots */}
        <div className="month-selector">
          {months.map((m, i) => (
            <button
              key={m.month}
              className={`month-dot ${i === currentIndex ? 'active' : ''}`}
              onClick={() => goToMonth(i)}
              aria-label={m.title}
              title={m.title}
            >
              <span className="month-dot-label">
                {(() => {
                  if (i === 0) return "Dec '24";
                  const monthNames = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
                  const monthNum = parseInt(m.month.split('-')[1]) - 1;
                  return monthNames[monthNum] + (m.month === '2025-12' ? " '25" : '');
                })()}
              </span>
            </button>
          ))}
        </div>
      </div>
    </section>
  );
};

export default MonthTimeline;
