import { motion } from 'framer-motion';
import { useInView } from 'react-intersection-observer';
import { useMemo } from 'react';
import { usePerson1, usePerson2, useSectionConfig } from '../context/ConfigContext';
import stats from '../data/stats.json';
import './WordCloud.css';

const filterWords = (words, extraStopwords = []) => {
  const baseSkip = ['don', 'didn', 'gonna', 'wanna', 'got', 'reacted', 'audio', 'message', 'really', 'very', 'much', 'more', 'little', 'right', 'something', 'maybe', 'kind', 'still', 'going', 'things', 'being', 'thing', 'too', 'here'];
  const skip = [...baseSkip, ...extraStopwords];
  return words.filter(w => !skip.includes(w.word));
};

const generatePositions = (count, seed = 1) => {
  const positions = [];
  for (let i = 0; i < count; i++) {
    const angle = (i * 137.5 + seed * 50) % 360;
    const radius = 30 + (i % 5) * 12;
    positions.push({
      x: Math.cos(angle * Math.PI / 180) * radius,
      y: Math.sin(angle * Math.PI / 180) * radius,
      delay: (i * 0.08) % 2,
      duration: 3 + (i % 3),
    });
  }
  return positions;
};

const FloatingWord = ({ word, count, maxCount, baseColor, position, index, colorPalette }) => {
  const size = 0.75 + (count / maxCount) * 1.5;
  const opacity = 0.6 + (count / maxCount) * 0.4;

  const color = colorPalette[index % colorPalette.length];

  const isTopWord = count / maxCount > 0.7;
  const isMidWord = count / maxCount > 0.4;

  return (
    <motion.span
      className={`floating-word ${isTopWord ? 'top-word' : ''} ${isMidWord && !isTopWord ? 'mid-word' : ''}`}
      initial={{ opacity: 0, scale: 0 }}
      animate={{
        opacity: 1,
        scale: 1,
        x: [0, position.x * 0.3, 0, -position.x * 0.2, 0],
        y: [0, -position.y * 0.3, 0, position.y * 0.2, 0],
      }}
      transition={{
        opacity: { duration: 0.5, delay: index * 0.05 },
        scale: { duration: 0.5, delay: index * 0.05, type: 'spring' },
        x: { duration: position.duration * 2, repeat: Infinity, ease: 'easeInOut', delay: position.delay },
        y: { duration: position.duration * 2.5, repeat: Infinity, ease: 'easeInOut', delay: position.delay + 0.5 },
      }}
      style={{
        fontSize: `${size}rem`,
        color,
        opacity,
        fontWeight: isTopWord ? 800 : isMidWord ? 600 : 500,
      }}
    >
      {word}
    </motion.span>
  );
};

const WordCloudSide = ({ words, color, label, maxCount, seed, colorPalette }) => {
  const { ref, inView } = useInView({ triggerOnce: true, threshold: 0.2 });
  const positions = useMemo(() => generatePositions(words.length, seed), [words.length, seed]);

  return (
    <div className="word-cloud-side" ref={ref}>
      <h3 className="side-label" style={{ color }}>{label}</h3>
      <div className="floating-container">
        {inView && words.map((item, idx) => (
          <FloatingWord
            key={item.word}
            word={item.word}
            count={item.count}
            maxCount={maxCount}
            position={positions[idx]}
            index={idx}
            colorPalette={colorPalette}
          />
        ))}
      </div>
    </div>
  );
};

const WordCloud = () => {
  const person1 = usePerson1();
  const person2 = usePerson2();
  const sectionConfig = useSectionConfig('word_cloud');
  const { ref, inView } = useInView({ triggerOnce: true, threshold: 0.1 });

  // Get word count and stopwords from config
  const wordCount = sectionConfig.word_count || 15;
  const extraStopwords = sectionConfig.extra_stopwords || [];

  // Map person names to data keys (handle both old hardcoded names and new structure)
  const person1KeyLower = person1.name.toLowerCase();
  const person2KeyLower = person2.name.toLowerCase();

  // Try to get words from stats.words with appropriate keys
  const person1WordKey = `${person1KeyLower}_top_30`;
  const person2WordKey = `${person2KeyLower}_top_30`;

  const person1Words = useMemo(
    () => filterWords(stats.words?.[person1WordKey] || stats.words?.marcus_top_30 || [], extraStopwords).slice(0, wordCount),
    [wordCount, extraStopwords]
  );
  const person2Words = useMemo(
    () => filterWords(stats.words?.[person2WordKey] || stats.words?.bonnie_top_30 || [], extraStopwords).slice(0, wordCount),
    [wordCount, extraStopwords]
  );

  const maxCount = Math.max(
    person1Words[0]?.count || 1,
    person2Words[0]?.count || 1
  );

  const person1Set = new Set(person1Words.slice(0, 10).map(w => w.word));
  const sharedWord = person2Words.slice(0, 10).find(w => person1Set.has(w.word))?.word || 'love';

  // Color palettes based on person colors
  const person1ColorPalette = [person1.color, person1.color, person1.color, person1.color, person1.color];
  const person2ColorPalette = [person2.color, person2.color, person2.color, person2.color, person2.color];

  return (
    <section className="word-cloud section" ref={ref}>
      <motion.h2
        className="section-title"
        initial={{ opacity: 0, y: 30 }}
        whileInView={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8 }}
        viewport={{ once: true }}
      >
        Words We Love
      </motion.h2>

      <motion.div
        className="word-stats"
        initial={{ opacity: 0 }}
        whileInView={{ opacity: 1 }}
        transition={{ duration: 0.8, delay: 0.2 }}
        viewport={{ once: true }}
      >
        <div className="word-stat">
          <span className="stat-num">{(stats.words?.total_words || 0).toLocaleString()}</span>
          <span className="stat-lbl">Total Words</span>
        </div>
        <div className="word-stat">
          <span className="stat-num">{(stats.words?.unique_words || 0).toLocaleString()}</span>
          <span className="stat-lbl">Unique Words</span>
        </div>
      </motion.div>

      <div className="split-cloud-container">
        <WordCloudSide
          words={person1Words}
          color={person1.color}
          label={person1.name}
          maxCount={maxCount}
          seed={1}
          colorPalette={person1ColorPalette}
        />

        <div className="cloud-divider">
          <motion.span
            className="shared-word"
            initial={{ scale: 0, rotate: -10 }}
            whileInView={{ scale: 1, rotate: 0 }}
            transition={{ duration: 0.6, delay: 0.8, type: 'spring' }}
            viewport={{ once: true }}
          >
            {sharedWord}
          </motion.span>
        </div>

        <WordCloudSide
          words={person2Words}
          color={person2.color}
          label={person2.name}
          maxCount={maxCount}
          seed={2}
          colorPalette={person2ColorPalette}
        />
      </div>
    </section>
  );
};

export default WordCloud;
