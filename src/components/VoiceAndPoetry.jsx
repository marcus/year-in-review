import { motion } from 'framer-motion';
import { useInView } from 'react-intersection-observer';
import { usePerson1, usePerson2, useSectionConfig } from '../context/ConfigContext';
import { useEffect, useState } from 'react';
import stats from '../data/stats.json';
import './VoiceAndPoetry.css';

const VoiceMemoStats = ({ person1, person2 }) => {
  const { ref, inView } = useInView({ triggerOnce: true, threshold: 0.3 });
  const total = stats.voice_memos.total || 0;
  const person1Count = stats.voice_memos[person1.name.toLowerCase()] || 0;
  const person2Count = stats.voice_memos[person2.name.toLowerCase()] || 0;
  const person1Percent = Math.round((person1Count / total) * 100);
  const person2Percent = 100 - person1Percent;

  return (
    <motion.div
      ref={ref}
      className="voice-memo-stats"
      initial={{ opacity: 0, y: 40, scale: 0.95 }}
      animate={inView ? { opacity: 1, y: 0, scale: 1 } : {}}
      transition={{ duration: 0.8, ease: [0.16, 1, 0.3, 1] }}
    >
      <motion.div
        className="voice-icon"
        initial={{ scale: 0 }}
        animate={inView ? { scale: 1 } : {}}
        transition={{ duration: 0.6, delay: 0.2, type: 'spring', bounce: 0.5 }}
      >
        🎙️
      </motion.div>
      <div className="voice-total">
        <motion.span
          className="voice-number"
          initial={{ opacity: 0 }}
          animate={inView ? { opacity: 1 } : {}}
          transition={{ duration: 0.6, delay: 0.3 }}
        >
          {total.toLocaleString()}
        </motion.span>
        <span className="voice-label">Voice Memos Exchanged</span>
      </div>
      <div className="voice-breakdown">
        <div className="voice-bar-container">
          <motion.div
            className="voice-bar person1"
            style={{ '--person-color': person1.color }}
            initial={{ width: 0 }}
            animate={inView ? { width: `${person1Percent}%` } : {}}
            transition={{ duration: 1.2, delay: 0.5, ease: [0.16, 1, 0.3, 1] }}
          />
          <motion.div
            className="voice-bar person2"
            style={{ '--person-color': person2.color }}
            initial={{ width: 0 }}
            animate={inView ? { width: `${person2Percent}%` } : {}}
            transition={{ duration: 1.2, delay: 0.7, ease: [0.16, 1, 0.3, 1] }}
          />
        </div>
        <motion.div
          className="voice-labels"
          initial={{ opacity: 0 }}
          animate={inView ? { opacity: 1 } : {}}
          transition={{ duration: 0.5, delay: 1 }}
        >
          <span className="person1-label" style={{ color: person1.color }}>{person1.name}: {person1Count}</span>
          <span className="person2-label" style={{ color: person2.color }}>{person2.name}: {person2Count}</span>
        </motion.div>
      </div>
    </motion.div>
  );
};

const PoetryCard = ({ poem, index, person1, person2 }) => {
  const { ref, inView } = useInView({ triggerOnce: true, threshold: 0.15 });
  const isPerson1 = poem.sender === person1.name;
  const senderClass = isPerson1 ? 'person1' : 'person2';
  const senderColor = isPerson1 ? person1.color : person2.color;

  return (
    <motion.div
      ref={ref}
      className={`poetry-card ${senderClass}`}
      style={{ '--person-color': senderColor }}
      initial={{ opacity: 0, y: 40 }}
      animate={inView ? { opacity: 1, y: 0 } : {}}
      transition={{
        duration: 0.7,
        delay: index * 0.12,
        ease: [0.16, 1, 0.3, 1]
      }}
      whileHover={{ scale: 1.02 }}
    >
      <div className="poetry-header">
        <span className="poetry-sender">{poem.sender}</span>
        <span className="poetry-date">
          {new Date(poem.date).toLocaleDateString('en-US', {
            month: 'short',
            day: 'numeric',
            year: 'numeric',
          })}
        </span>
      </div>
      <p className="poetry-text">{poem.text}</p>
    </motion.div>
  );
};

const VoiceAndPoetry = () => {
  const person1 = usePerson1();
  const person2 = usePerson2();
  const sectionConfig = useSectionConfig('voice_and_poetry');
  const [curatedPoems, setCuratedPoems] = useState([]);

  useEffect(() => {
    const loadCuratedContent = async () => {
      if (sectionConfig.curated_file) {
        try {
          const response = await fetch(sectionConfig.curated_file);
          const data = await response.json();
          setCuratedPoems(data);
        } catch (error) {
          console.error('Error loading curated poetry:', error);
          setCuratedPoems([]);
        }
      }
    };

    loadCuratedContent();
  }, [sectionConfig.curated_file]);

  // Use curated poems if available, otherwise default poems
  const poemsToDisplay = curatedPoems.length > 0 ? curatedPoems : [
    {
      date: "2024-12-29 17:22:11",
      sender: person1.name,
      text: "This is a placeholder for a meaningful message exchanged between the two people. It captures a moment of gratitude or connection that was shared during the year.",
    },
    {
      date: "2025-01-04 22:08:10",
      sender: person1.name,
      text: "Another example of a heartfelt message that illustrates the bond and experiences shared throughout 2025. These reflections help make the year-in-review personal and memorable.",
    },
    {
      date: "2025-01-06 21:33:20",
      sender: person2.name,
      text: "A poetic reflection or a shared observation that highlights the beauty of the moments experienced together. This placeholder section is designed to showcase the written words that defined the year.",
    },
  ];

  return (
    <section className="voice-poetry section">
      <motion.h2
        className="section-title"
        initial={{ opacity: 0, y: 30 }}
        whileInView={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8, ease: [0.16, 1, 0.3, 1] }}
        viewport={{ once: true }}
      >
        Words Spoken & Written
      </motion.h2>

      {sectionConfig.show_voice_memos !== false && <VoiceMemoStats person1={person1} person2={person2} />}

      <motion.div
        className="poetry-section"
        initial={{ opacity: 0, y: 20 }}
        whileInView={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8, delay: 0.2, ease: [0.16, 1, 0.3, 1] }}
        viewport={{ once: true }}
      >
        <h3 className="poetry-title">Poetry & Prose</h3>
        <p className="poetry-subtitle">
          {stats.poetry.total_found.toLocaleString()} meaningful moments captured in words
        </p>
      </motion.div>

      <div className="poetry-grid">
        {poemsToDisplay.map((poem, idx) => (
          <PoetryCard key={idx} poem={poem} index={idx} person1={person1} person2={person2} />
        ))}
      </div>
    </section>
  );
};

export default VoiceAndPoetry;
