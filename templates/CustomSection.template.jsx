/**
 * Custom Section Template
 *
 * How to use:
 * 1. Copy this file to src/components/YourSectionName.jsx
 * 2. Copy CustomSection.template.css to src/components/YourSectionName.css
 * 3. Rename the component and update the className
 * 4. Customize the content
 * 5. Import in src/App.jsx
 * 6. Add section ID to config.yaml sections.enabled
 *
 * This template includes:
 * - Scroll-triggered animations (framer-motion + intersection-observer)
 * - Config context integration
 * - Consistent styling patterns
 */

import { motion } from 'framer-motion';
import { useInView } from 'react-intersection-observer';
import { useConfig, usePerson1, usePerson2 } from '../context/ConfigContext';
import stats from '../data/stats.json';
import './YourSectionName.css';

const YourSectionName = () => {
  // Intersection observer for scroll-triggered animations
  const { ref, inView } = useInView({
    triggerOnce: true,
    threshold: 0.2
  });

  // Get person info from config
  const person1 = usePerson1();
  const person2 = usePerson2();

  // Get section-specific config (if you added any)
  const { sections } = useConfig();
  const sectionConfig = sections.config?.your_section_name || {};

  return (
    <section className="your-section-name section">
      {/* Animated title */}
      <motion.h2
        className="section-title"
        initial={{ opacity: 0, y: 30 }}
        whileInView={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8 }}
        viewport={{ once: true }}
      >
        Your Section Title
      </motion.h2>

      {/* Main content with scroll animation */}
      <motion.div
        ref={ref}
        className="your-section-content"
        initial={{ opacity: 0, y: 30 }}
        animate={inView ? { opacity: 1, y: 0 } : {}}
        transition={{ duration: 0.6 }}
      >
        {/* Example: Using person names */}
        <div className="person-card person1">
          <h3 style={{ color: person1.color }}>{person1.name}</h3>
          <p>Content for {person1.name}</p>
        </div>

        <div className="person-card person2">
          <h3 style={{ color: person2.color }}>{person2.name}</h3>
          <p>Content for {person2.name}</p>
        </div>

        {/* Example: Using stats data */}
        <div className="stats-display">
          <p>Total messages: {stats.basic?.total_messages || 0}</p>
        </div>
      </motion.div>
    </section>
  );
};

export default YourSectionName;
