import { motion } from 'framer-motion';
import { useInView } from 'react-intersection-observer';
import { usePerson1, usePerson2 } from '../context/ConfigContext';
import stats from '../data/stats.json';
import './EmojiSection.css';

const EmojiCard = ({ emoji, count, index, maxCount }) => {
  const { ref, inView } = useInView({ triggerOnce: true, threshold: 0.3 });
  const size = 1 + (count / maxCount) * 1.5;

  return (
    <motion.div
      ref={ref}
      className="emoji-card"
      initial={{ opacity: 0, scale: 0 }}
      animate={inView ? { opacity: 1, scale: 1 } : {}}
      transition={{ duration: 0.4, delay: index * 0.05, type: 'spring' }}
      style={{ fontSize: `${size}rem` }}
    >
      <span className="emoji">{emoji}</span>
      <span className="emoji-count">{count.toLocaleString()}</span>
    </motion.div>
  );
};

const PersonEmojis = ({ name, data, color, delay }) => {
  const { ref, inView } = useInView({ triggerOnce: true, threshold: 0.2 });

  // Handle missing or empty data gracefully
  if (!data || !data.top_10 || data.top_10.length === 0) {
    return (
      <motion.div
        ref={ref}
        className="person-emojis"
        initial={{ opacity: 0, y: 30 }}
        animate={inView ? { opacity: 1, y: 0 } : {}}
        transition={{ duration: 0.6, delay }}
      >
        <h3 className="person-name" style={{ color }}>{name}'s Favorites</h3>
        <p className="emoji-total">No emoji data available</p>
      </motion.div>
    );
  }

  const maxCount = data.top_10[0]?.count || 1;

  return (
    <motion.div
      ref={ref}
      className="person-emojis"
      initial={{ opacity: 0, y: 30 }}
      animate={inView ? { opacity: 1, y: 0 } : {}}
      transition={{ duration: 0.6, delay }}
    >
      <h3 className="person-name" style={{ color }}>
        {name}'s Favorites
      </h3>
      <p className="emoji-total">{data.total.toLocaleString()} emojis used</p>
      <div className="emoji-grid">
        {data.top_10.map((item, idx) => (
          <EmojiCard
            key={idx}
            emoji={item.emoji}
            count={item.count}
            index={idx}
            maxCount={maxCount}
          />
        ))}
      </div>
    </motion.div>
  );
};

const EmojiSection = () => {
  const person1 = usePerson1();
  const person2 = usePerson2();

  // Get emoji data for both people - support both old and new stats structure
  const person1Key = person1.name.toLowerCase();
  const person2Key = person2.name.toLowerCase();

  const person1Data = stats.emojis.person1?.emojis || stats.emojis[person1Key] || {};
  const person2Data = stats.emojis.person2?.emojis || stats.emojis[person2Key] || {};

  const totalEmojis = (person1Data.total || 0) + (person2Data.total || 0);

  return (
    <section className="emoji-section section">
      <motion.h2
        className="section-title"
        initial={{ opacity: 0, y: 30 }}
        whileInView={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8 }}
        viewport={{ once: true }}
      >
        How We Feel
      </motion.h2>

      <motion.div
        className="emoji-total-display"
        initial={{ opacity: 0, scale: 0.8 }}
        whileInView={{ opacity: 1, scale: 1 }}
        transition={{ duration: 0.8, delay: 0.2 }}
        viewport={{ once: true }}
      >
        <span className="total-number">{totalEmojis.toLocaleString()}</span>
        <span className="total-label">Emojis Shared</span>
      </motion.div>

      <div className="emojis-comparison">
        <PersonEmojis
          name={person1.name}
          data={person1Data}
          color={person1.color}
          delay={0.3}
        />
        <PersonEmojis
          name={person2.name}
          data={person2Data}
          color={person2.color}
          delay={0.4}
        />
      </div>

      <motion.div
        className="shared-favorite"
        initial={{ opacity: 0 }}
        whileInView={{ opacity: 1 }}
        transition={{ duration: 0.8, delay: 0.5 }}
        viewport={{ once: true }}
      >
        <p>Our shared favorite:</p>
        <span className="big-emoji">❤️</span>
        <p className="favorite-note">Love is always #1</p>
      </motion.div>
    </section>
  );
};

export default EmojiSection;
