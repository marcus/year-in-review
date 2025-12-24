import { motion } from 'framer-motion';
import './MilestoneItem.css';

const MilestoneItem = ({ milestone, index }) => {
  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric'
    });
  };

  const getIcon = (type) => {
    switch (type) {
      case 'first_date':
        return (
          <svg viewBox="0 0 24 24" fill="currentColor" className="milestone-icon">
            <path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"/>
          </svg>
        );
      case 'trip':
        return (
          <svg viewBox="0 0 24 24" fill="currentColor" className="milestone-icon">
            <path d="M21 16v-2l-8-5V3.5c0-.83-.67-1.5-1.5-1.5S10 2.67 10 3.5V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5l8 2.5z"/>
          </svg>
        );
      case 'milestone':
        return (
          <svg viewBox="0 0 24 24" fill="currentColor" className="milestone-icon">
            <path d="M12 17.27L18.18 21l-1.64-7.03L22 9.24l-7.19-.61L12 2 9.19 8.63 2 9.24l5.46 4.73L5.82 21z"/>
          </svg>
        );
      case 'event':
        return (
          <svg viewBox="0 0 24 24" fill="currentColor" className="milestone-icon">
            <path d="M19 3h-1V1h-2v2H8V1H6v2H5c-1.11 0-1.99.9-1.99 2L3 19c0 1.1.89 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zm0 16H5V8h14v11zM7 10h5v5H7z"/>
          </svg>
        );
      case 'celebration':
        return (
          <svg viewBox="0 0 24 24" fill="currentColor" className="milestone-icon">
            <path d="M2 22l14-5-9-9-5 14zm12.53-9.47l5.59-5.59c.49-.49 1.28-.49 1.77 0l.59.59c.49.49.49 1.28 0 1.77l-5.59 5.59-2.36-2.36z"/>
          </svg>
        );
      default:
        return (
          <svg viewBox="0 0 24 24" fill="currentColor" className="milestone-icon">
            <circle cx="12" cy="12" r="8"/>
          </svg>
        );
    }
  };

  const getAccentColor = (type) => {
    switch (type) {
      case 'first_date':
      case 'celebration':
        return 'var(--accent-pink)';
      case 'trip':
      case 'event':
        return 'var(--accent-cyan)';
      case 'milestone':
        return 'var(--accent-orange)';
      default:
        return 'var(--accent-pink)';
    }
  };

  return (
    <motion.div
      className="milestone-item"
      initial={{ opacity: 0, x: -40, y: 10 }}
      whileInView={{ opacity: 1, x: 0, y: 0 }}
      viewport={{ once: true, margin: "-50px" }}
      transition={{
        duration: 0.6,
        delay: index * 0.1,
        ease: [0.16, 1, 0.3, 1]
      }}
      style={{ '--accent-color': getAccentColor(milestone.type) }}
    >
      <motion.div
        className="milestone-icon-container"
        initial={{ scale: 0, rotate: -20 }}
        whileInView={{ scale: 1, rotate: 0 }}
        viewport={{ once: true }}
        transition={{
          duration: 0.5,
          delay: index * 0.1 + 0.15,
          type: 'spring',
          bounce: 0.4
        }}
      >
        {getIcon(milestone.type)}
      </motion.div>

      <div className="milestone-content">
        <div className="milestone-header">
          <motion.h3
            className="milestone-title"
            initial={{ opacity: 0, y: 10 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.4, delay: index * 0.1 + 0.2 }}
          >
            {milestone.title}
          </motion.h3>
          <motion.time
            className="milestone-date"
            initial={{ opacity: 0, scale: 0.8 }}
            whileInView={{ opacity: 1, scale: 1 }}
            viewport={{ once: true }}
            transition={{ duration: 0.3, delay: index * 0.1 + 0.25 }}
          >
            {formatDate(milestone.date)}
          </motion.time>
        </div>
        <motion.p
          className="milestone-description"
          initial={{ opacity: 0 }}
          whileInView={{ opacity: 1 }}
          viewport={{ once: true }}
          transition={{ duration: 0.5, delay: index * 0.1 + 0.3 }}
        >
          {milestone.description}
        </motion.p>
      </div>
    </motion.div>
  );
};

export default MilestoneItem;
