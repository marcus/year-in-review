import { motion } from 'framer-motion';
import { usePerson1, usePerson2 } from '../../context/ConfigContext';
import './QuoteBubble.css';

const QuoteBubble = ({ quote, index }) => {
  const person1 = usePerson1();
  const person2 = usePerson2();

  const isPerson1 = quote.sender === person1.name;
  const personData = isPerson1 ? person1 : person2;
  const senderClass = isPerson1 ? 'person1' : 'person2';

  // Format date string (e.g., "Dec 29, 2024 • 5:22 PM")
  const formatDate = (dateStr) => {
    const date = new Date(dateStr);
    const options = { month: 'short', day: 'numeric', year: 'numeric' };
    const datePart = date.toLocaleDateString('en-US', options);
    const timePart = date.toLocaleTimeString('en-US', {
      hour: 'numeric',
      minute: '2-digit',
      hour12: true
    });
    return `${datePart} • ${timePart}`;
  };

  return (
    <motion.div
      className={`quote-bubble-container ${senderClass}`}
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{
        duration: 0.5,
        delay: index * 0.1,
        ease: [0.22, 1, 0.36, 1]
      }}
      style={{ '--person-color': personData.color }}
    >
      <div className="quote-bubble-wrapper">
        <div className="quote-sender">{quote.sender}</div>
        <div className="quote-bubble">
          <p className="quote-text">{quote.text}</p>
        </div>
        <div className="quote-metadata">
          <div className="quote-date">{formatDate(quote.date)}</div>
          {quote.context && (
            <div className="quote-context">{quote.context}</div>
          )}
        </div>
      </div>
    </motion.div>
  );
};

export default QuoteBubble;
