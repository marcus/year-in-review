import { motion } from 'framer-motion';
import { useInView } from 'react-intersection-observer';
import { useEffect, useState } from 'react';
import { usePerson1, usePerson2, useSectionConfig } from '../context/ConfigContext';
import stats from '../data/stats.json';
import imagesData from '../data/images.json';
import './ByTheNumbers.css';

const AnimatedNumber = ({ value, duration = 2 }) => {
  const [count, setCount] = useState(0);
  const { ref, inView } = useInView({ triggerOnce: true, threshold: 0.3 });

  useEffect(() => {
    if (inView) {
      let start = 0;
      const end = parseInt(value);
      const incrementTime = (duration * 1000) / end;

      const timer = setInterval(() => {
        start += Math.ceil(end / 100);
        if (start >= end) {
          setCount(end);
          clearInterval(timer);
        } else {
          setCount(start);
        }
      }, incrementTime);

      return () => clearInterval(timer);
    }
  }, [inView, value, duration]);

  return <span ref={ref}>{count.toLocaleString()}</span>;
};

const StatCard = ({ number, label, delay = 0 }) => {
  const { ref, inView } = useInView({ triggerOnce: true, threshold: 0.3 });

  return (
    <motion.div
      ref={ref}
      className="stat-card"
      initial={{ opacity: 0, y: 50 }}
      animate={inView ? { opacity: 1, y: 0 } : {}}
      transition={{ duration: 0.6, delay }}
    >
      <div className="stat-number">
        <AnimatedNumber value={number} />
      </div>
      <div className="stat-label">{label}</div>
    </motion.div>
  );
};

const ByTheNumbers = () => {
  const person1 = usePerson1();
  const person2 = usePerson2();
  const sectionConfig = useSectionConfig('by_the_numbers');

  const person1Key = person1.name.toLowerCase();
  const person2Key = person2.name.toLowerCase();

  const totalMessages = stats.basic.total_messages;
  const picturesShared = imagesData.copied || imagesData.total;
  const daysWithMessages = stats.patterns.total_days_with_messages;
  const longestStreak = stats.patterns.longest_streak_days;
  const totalEmojis = (stats.emojis[person1Key] || stats.emojis.marcus || {}).total + (stats.emojis[person2Key] || stats.emojis.bonnie || {}).total || 0;
  const spotifyLinks = stats.spotify.total;

  return (
    <section className="by-the-numbers section">
      <motion.h2
        className="section-title"
        initial={{ opacity: 0, y: 30 }}
        whileInView={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8 }}
        viewport={{ once: true }}
      >
        By The Numbers
      </motion.h2>

      <div className="stats-grid">
        <StatCard number={totalMessages} label="Messages Exchanged" delay={0.1} />
        <StatCard number={picturesShared} label="Pictures Shared" delay={0.2} />
        <StatCard number={daysWithMessages} label="Days Connected" delay={0.3} />
        <StatCard number={longestStreak} label="Longest Streak (Days)" delay={0.4} />
        <StatCard number={totalEmojis} label="Emojis Used" delay={0.5} />
        {sectionConfig.show_spotify && spotifyLinks > 0 && <StatCard number={spotifyLinks} label="Songs Shared" delay={0.6} />}
      </div>

      <motion.div
        className="breakdown"
        initial={{ opacity: 0 }}
        whileInView={{ opacity: 1 }}
        transition={{ duration: 0.8, delay: 0.8 }}
        viewport={{ once: true }}
      >
        <p className="breakdown-text">
          <span style={{ color: person1.color }}>{person1.name}</span> sent <span className="highlight" style={{ color: person1.color }}>{(stats.basic[`${person1Key}_sent`] || stats.basic.marcus_sent || 0).toLocaleString()}</span> messages
          <br />
          <span style={{ color: person2.color }}>{person2.name}</span> sent <span className="highlight" style={{ color: person2.color }}>{(stats.basic[`${person2Key}_sent`] || stats.basic.bonnie_sent || 0).toLocaleString()}</span> messages
        </p>
      </motion.div>
    </section>
  );
};

export default ByTheNumbers;
