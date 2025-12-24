import { motion } from 'framer-motion';
import { usePerson1, usePerson2 } from '../../context/ConfigContext';
import { getTrackFromUrl } from '../../utils/spotify';
import './MonthSongList.css';

const MonthSongList = ({ songs }) => {
  const person1 = usePerson1();
  const person2 = usePerson2();

  if (!songs || songs.length === 0) return null;

  const container = {
    hidden: { opacity: 0 },
    show: {
      opacity: 1,
      transition: {
        staggerChildren: 0.1
      }
    }
  };

  const item = {
    hidden: { opacity: 0, x: -20 },
    show: { opacity: 1, x: 0 }
  };

  const getSenderClass = (sender) => {
    if (sender === person1.name) return 'sender-person1';
    if (sender === person2.name) return 'sender-person2';
    return 'sender-unknown';
  };

  const getSenderColor = (sender) => {
    if (sender === person1.name) return person1.color;
    if (sender === person2.name) return person2.color;
    return '#666';
  };

  return (
    <motion.div
      className="month-song-list"
      variants={container}
      initial="hidden"
      animate="show"
    >
      {songs.map((song, index) => {
        const track = getTrackFromUrl(song.url);
        const sender = song.sender || 'Unknown';
        const senderClass = getSenderClass(sender);
        const senderColor = getSenderColor(sender);

        return (
          <motion.a
            key={index}
            href={song.url}
            target="_blank"
            rel="noopener noreferrer"
            className="song-card"
            variants={item}
            whileHover={{ scale: 1.02, x: 4 }}
            whileTap={{ scale: 0.98 }}
            style={{ '--sender-color': senderColor }}
          >
            {track ? (
              <>
                <div className="song-album-art">
                  <img
                    src={track.album_art_small || track.album_art}
                    alt={`${track.name} album art`}
                    loading="lazy"
                  />
                </div>
                <div className="song-info">
                  <div className="song-header">
                    <span className={`sender-dot ${senderClass}`} />
                    <span className="song-title">{track.name}</span>
                  </div>
                  <div className="song-artist">{track.artist}</div>
                  {song.context && (
                    <div className="song-context">{song.context}</div>
                  )}
                </div>
              </>
            ) : (
              <div className="song-info song-not-found">
                <div className="song-header">
                  <span className={`sender-dot ${senderClass}`} />
                  <span className="song-title">Spotify Track</span>
                </div>
                <div className="song-artist">
                  {song.url.split('/').pop().split('?')[0]}
                </div>
                {song.context && (
                  <div className="song-context">{song.context}</div>
                )}
              </div>
            )}
          </motion.a>
        );
      })}
    </motion.div>
  );
};

export default MonthSongList;
