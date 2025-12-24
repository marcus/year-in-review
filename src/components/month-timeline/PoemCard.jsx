import { motion } from 'framer-motion';
import { usePerson1, usePerson2 } from '../../context/ConfigContext';
import './PoemCard.css';

const PoemCard = ({ poem, index }) => {
  const person1 = usePerson1();
  const person2 = usePerson2();

  const isPerson1 = poem.sender === person1.name;
  const personData = isPerson1 ? person1 : person2;
  const senderClass = isPerson1 ? 'person1' : 'person2';

  // Parse date for display
  const formatDate = (dateStr) => {
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric'
    });
  };

  return (
    <motion.div
      className={`poem-card ${senderClass}`}
      initial={{ opacity: 0, y: 20 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, margin: '-50px' }}
      transition={{ duration: 0.6, delay: index * 0.1 }}
      style={{ '--person-color': personData.color }}
    >
      <div className="poem-card-border">
        <div className="poem-card-content">
          {poem.title && (
            <h3 className="poem-title">{poem.title}</h3>
          )}

          {poem.type === 'image' && poem.image_filename && (
            <div className="poem-image">
              <img
                src={`/images/${poem.image_filename}`}
                alt={poem.title || 'Poem image'}
                loading="lazy"
              />
            </div>
          )}

          <div className="poem-text">
            {poem.text}
          </div>

          {poem.context && (
            <p className="poem-context">{poem.context}</p>
          )}

          <div className="poem-meta">
            <span className="poem-sender">{poem.sender}</span>
            <span className="poem-separator">•</span>
            <span className="poem-date">{formatDate(poem.date)}</span>
          </div>
        </div>
      </div>
    </motion.div>
  );
};

export default PoemCard;
