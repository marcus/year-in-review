import { motion } from 'framer-motion';
import { useConfig } from '../context/ConfigContext';
import { interpolateTemplate } from '../utils/interpolate';
import './Hero.css';

const Hero = () => {
  const config = useConfig();
  const { hero, dates, people } = config;
  const interpolatedTitle = interpolateTemplate(hero.title, { person1: people.person1, person2: people.person2 });

  return (
    <section className="hero section">
      <motion.div
        className="hero-content"
        initial={{ opacity: 0, y: 50 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 1, ease: "easeOut" }}
      >
        <motion.div
          className="hero-photo-frame"
          initial={{ opacity: 0, scale: 0.8, rotate: -3 }}
          animate={{ opacity: 1, scale: 1, rotate: -2 }}
          transition={{ duration: 1, delay: 0.2, ease: "easeOut" }}
        >
          <img src={hero.photo ? `/images/${hero.photo}` : '/images/default-hero.png'} alt={hero.alt_text} />
        </motion.div>

        <motion.h1
          className="hero-title"
          initial={{ opacity: 0, scale: 0.8 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 1.2, delay: 0.3, ease: "easeOut" }}
        >
          {interpolatedTitle}
          <br />
          <span className="gradient-text">{hero.subtitle}</span>
        </motion.h1>

        <motion.div
          className="hero-subtitle"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.8, delay: 1 }}
        >
          <p>{dates.display_range}</p>
        </motion.div>
      </motion.div>

      <motion.div
        className="scroll-indicator"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{
          duration: 0.8,
          delay: 1.5,
        }}
      >
        <motion.div
          className="scroll-arrow"
          animate={{ y: [0, 10, 0] }}
          transition={{
            duration: 1.5,
            repeat: Infinity,
            ease: "easeInOut"
          }}
        >
          ↓
        </motion.div>
        <p>Scroll to explore</p>
      </motion.div>
    </section>
  );
};

export default Hero;
