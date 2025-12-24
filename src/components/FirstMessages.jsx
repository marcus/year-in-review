import { motion } from 'framer-motion';
import { useInView } from 'react-intersection-observer';
import { usePerson1, usePerson2, useSectionConfig } from '../context/ConfigContext';
import stats from '../data/stats.json';
import './FirstMessages.css';

const SpotifyMiniEmbed = ({ url }) => {
  const trackId = url.match(/track\/([a-zA-Z0-9]+)/)?.[1];
  if (!trackId) return null;

  return (
    <iframe
      src={`https://open.spotify.com/embed/track/${trackId}?utm_source=generator&theme=0`}
      width="100%"
      height="80"
      frameBorder="0"
      allow="autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture"
      loading="lazy"
      title="Spotify Track"
      className="spotify-mini-embed"
    />
  );
};

const MessageBubble = ({ message, index, person1, person2 }) => {
  const { ref, inView } = useInView({ triggerOnce: true, threshold: 0.3 });
  const isFromPerson1 = message.sender === person1.name;
  const hasSpotify = message.spotify_url;

  const formatDate = (dateStr) => {
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      hour: 'numeric',
      minute: '2-digit'
    });
  };

  const cleanText = (text) => {
    // Remove spotify URLs from text since we show embed
    return text
      .replace(/https?:\/\/open\.spotify\.com\/[^\s]+/g, '')
      .replace(/\s*&__kIM.*$/, '')
      .trim();
  };

  const linkifyText = (text) => {
    // Convert URLs to clickable links
    const urlRegex = /(https?:\/\/[^\s]+)/g;
    const parts = text.split(urlRegex);

    return parts.map((part, index) => {
      if (part.match(urlRegex)) {
        return (
          <a key={index} href={part} target="_blank" rel="noopener noreferrer">
            {part}
          </a>
        );
      }
      return part;
    });
  };

  const displayText = cleanText(message.text);
  const personColor = isFromPerson1 ? person1.color : person2.color;
  const senderClass = isFromPerson1 ? 'person1' : 'person2';

  return (
    <motion.div
      ref={ref}
      className={`message-bubble ${senderClass} ${hasSpotify ? 'has-spotify' : ''}`}
      initial={{ opacity: 0, x: isFromPerson1 ? 50 : -50 }}
      animate={inView ? { opacity: 1, x: 0 } : {}}
      transition={{ duration: 0.5, delay: index * 0.15 }}
      style={{ '--person-color': personColor }}
    >
      <div className="message-sender">{message.sender}</div>
      {displayText && <div className="message-text">{linkifyText(displayText)}</div>}
      {hasSpotify && <SpotifyMiniEmbed url={message.spotify_url} />}
      <div className="message-time">{formatDate(message.date)}</div>
    </motion.div>
  );
};

const FirstMessages = () => {
  const person1 = usePerson1();
  const person2 = usePerson2();
  const sectionConfig = useSectionConfig('first_messages');

  const allMessages = stats.first_messages || [];
  const messageCount = sectionConfig.message_count || allMessages.length;
  const messages = allMessages.slice(0, messageCount);
  const startDate = new Date(stats.basic?.date_range?.start || '2025-01-01');

  return (
    <section className="first-messages section">
      <motion.h2
        className="section-title"
        initial={{ opacity: 0, y: 30 }}
        whileInView={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8 }}
        viewport={{ once: true }}
      >
        Where It All Began
      </motion.h2>

      <motion.p
        className="section-subtitle"
        initial={{ opacity: 0 }}
        whileInView={{ opacity: 1 }}
        transition={{ duration: 0.8, delay: 0.3 }}
        viewport={{ once: true }}
      >
        {startDate.toLocaleDateString('en-US', {
          weekday: 'long',
          month: 'long',
          day: 'numeric',
          year: 'numeric'
        })}
      </motion.p>

      <div className="messages-container">
        {messages.map((msg, idx) => (
          <MessageBubble key={idx} message={msg} index={idx} person1={person1} person2={person2} />
        ))}
      </div>

      <motion.div
        className="first-messages-footer"
        initial={{ opacity: 0 }}
        whileInView={{ opacity: 1 }}
        transition={{ duration: 0.8, delay: 0.5 }}
        viewport={{ once: true }}
      >
        <p>And the conversation never stopped...</p>
      </motion.div>
    </section>
  );
};

export default FirstMessages;
