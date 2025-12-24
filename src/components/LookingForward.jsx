import { motion } from 'framer-motion';
import { useSectionConfig, usePerson1 } from '../context/ConfigContext';
import './LookingForward.css';

const LookingForward = () => {
  const person1 = usePerson1();
  const sectionConfig = useSectionConfig('looking_forward');

  // Get config values with fallbacks
  const message = sectionConfig.message || "Here's to many more messages, songs shared,\nand moments together.";
  const signature = sectionConfig.signature || `Love,\n${person1.name}`;

  // Parse signature to separate "Love," from the name
  const signatureParts = signature.split('\n');
  const signaturePrefix = signatureParts[0] || 'Love,';
  const signatureName = signatureParts[1] || person1.name;

  return (
    <section className="looking-forward section">
      <motion.div
        className="closing-content"
        initial={{ opacity: 0, y: 50 }}
        whileInView={{ opacity: 1, y: 0 }}
        transition={{ duration: 1 }}
        viewport={{ once: true }}
      >
        <motion.h2
          className="closing-title"
          initial={{ opacity: 0, scale: 0.9 }}
          whileInView={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.8, delay: 0.2 }}
          viewport={{ once: true }}
        >
          One Year Down
        </motion.h2>

        <motion.p
          className="closing-subtitle"
          initial={{ opacity: 0 }}
          whileInView={{ opacity: 1 }}
          transition={{ duration: 0.8, delay: 0.4 }}
          viewport={{ once: true }}
        >
          So much more to come
        </motion.p>

        <motion.div
          className="heart-container"
          initial={{ opacity: 0, scale: 0 }}
          whileInView={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.6, delay: 0.6, type: 'spring' }}
          viewport={{ once: true }}
        >
          <span className="closing-heart">❤️</span>
        </motion.div>

        <motion.p
          className="closing-message"
          initial={{ opacity: 0 }}
          whileInView={{ opacity: 1 }}
          transition={{ duration: 0.8, delay: 0.8 }}
          viewport={{ once: true }}
        >
          {message.split('\n').map((line, i) => (
            <span key={i}>
              {line}
              {i < message.split('\n').length - 1 && <br />}
            </span>
          ))}
        </motion.p>

        <motion.p
          className="closing-signature"
          initial={{ opacity: 0 }}
          whileInView={{ opacity: 1 }}
          transition={{ duration: 0.8, delay: 1 }}
          viewport={{ once: true }}
        >
          {signaturePrefix}<br />
          <span className="signature-names">{signatureName}</span>
        </motion.p>
      </motion.div>
    </section>
  );
};

export default LookingForward;
