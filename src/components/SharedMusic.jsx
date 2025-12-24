import React from 'react';
import { motion } from 'framer-motion';
import { useInView } from 'react-intersection-observer';
import { usePerson1, usePerson2, useSectionConfig } from '../context/ConfigContext';
import stats from '../data/stats.json';
import spotifyTracks from '../data/spotify_tracks.json';
import './SharedMusic.css';

const TrackCard = ({ track }) => {
  return (
    <a
      href={track.spotify_url}
      target="_blank"
      rel="noopener noreferrer"
      className="track-card"
    >
      <div className="track-art">
        <img src={track.album_art} alt={track.album} loading="lazy" />
        <div className="track-play-overlay">
          <svg viewBox="0 0 24 24" fill="currentColor">
            <path d="M8 5v14l11-7z"/>
          </svg>
        </div>
      </div>
      <div className="track-info">
        <span className="track-name">{track.name}</span>
        <span className="track-artist">{track.artist}</span>
      </div>
    </a>
  );
};

const MusicTimeline = ({ person1, person2 }) => {
  const { ref, inView } = useInView({ triggerOnce: true, threshold: 0.2 });
  const [hoveredMonth, setHoveredMonth] = React.useState(null);

  const monthlyData = {};
  const person1Key = person1.name.toLowerCase();
  const person2Key = person2.name.toLowerCase();

  const links = stats.spotify?.links || [];
  links.forEach(link => {
    const date = new Date(link.date);
    const monthKey = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}`;
    const monthLabel = date.toLocaleDateString('en-US', { month: 'short', year: '2-digit' });
    if (!monthlyData[monthKey]) {
      monthlyData[monthKey] = { label: monthLabel, [person1Key]: 0, [person2Key]: 0 };
    }
    if (link.sender === person1.name) {
      monthlyData[monthKey][person1Key]++;
    } else {
      monthlyData[monthKey][person2Key]++;
    }
  });

  const sortedKeys = Object.keys(monthlyData).sort();
  const timelineData = sortedKeys.map(key => monthlyData[key]);
  const maxTotal = Math.max(...timelineData.map(d => d[person1Key] + d[person2Key]));

  return (
    <motion.div
      ref={ref}
      className="music-timeline"
      initial={{ opacity: 0, y: 30 }}
      animate={inView ? { opacity: 1, y: 0 } : {}}
      transition={{ duration: 0.8 }}
    >
      <h3 className="timeline-title">Songs Shared Over Time</h3>
      <div className="timeline-bars">
        {timelineData.map((month, idx) => (
          <div
            key={idx}
            className="timeline-bar-group"
            onMouseEnter={() => setHoveredMonth(idx)}
            onMouseLeave={() => setHoveredMonth(null)}
          >
            {hoveredMonth === idx && (
              <div className="timeline-tooltip">
                <span className="tooltip-total">{month[person1Key] + month[person2Key]}</span>
                <span className="tooltip-breakdown">
                  <span className="person1" style={{ color: person1.color }}>{month[person1Key]}</span> + <span className="person2" style={{ color: person2.color }}>{month[person2Key]}</span>
                </span>
              </div>
            )}
            <div className="timeline-bar-container">
              <motion.div
                className="timeline-bar person1"
                style={{ '--person-color': person1.color }}
                initial={{ height: 0 }}
                animate={inView ? { height: `${(month[person1Key] / maxTotal) * 100}%` } : {}}
                transition={{ duration: 0.6, delay: idx * 0.05 }}
              />
              <motion.div
                className="timeline-bar person2"
                style={{ '--person-color': person2.color }}
                initial={{ height: 0 }}
                animate={inView ? { height: `${(month[person2Key] / maxTotal) * 100}%` } : {}}
                transition={{ duration: 0.6, delay: idx * 0.05 + 0.1 }}
              />
            </div>
            <span className="timeline-label">{month.label}</span>
          </div>
        ))}
      </div>
      <div className="timeline-legend">
        <span className="legend-item person1" style={{ '--person-color': person1.color }}>{person1.name}</span>
        <span className="legend-item person2" style={{ '--person-color': person2.color }}>{person2.name}</span>
      </div>
    </motion.div>
  );
};

const getTrackId = (url) => url.match(/track\/([a-zA-Z0-9]+)/)?.[1];

const getSampledTracks = (maxTracks = 100) => {
  const links = stats.spotify?.links || [];
  if (links.length === 0) return [];

  const linksWithDates = links
    .map(link => ({
      ...link,
      trackId: getTrackId(link.url),
      timestamp: new Date(link.date).getTime()
    }))
    .filter(link => link.trackId)
    .sort((a, b) => a.timestamp - b.timestamp);

  const sampleSize = maxTracks;
  const step = Math.max(1, Math.floor(linksWithDates.length / sampleSize));
  const sampledIds = new Set();
  const sampled = [];

  for (let i = 0; i < linksWithDates.length && sampled.length < sampleSize; i += step) {
    const link = linksWithDates[i];
    if (!sampledIds.has(link.trackId)) {
      sampledIds.add(link.trackId);
      const track = spotifyTracks.find(t => t.id === link.trackId);
      if (track) {
        sampled.push(track);
      }
    }
  }

  return sampled;
};

const SharedMusic = () => {
  const person1 = usePerson1();
  const person2 = usePerson2();
  const sectionConfig = useSectionConfig('shared_music');

  const person1Key = person1.name.toLowerCase();
  const person2Key = person2.name.toLowerCase();

  const maxTracks = sectionConfig.max_tracks || 100;
  const tracks = React.useMemo(() => getSampledTracks(maxTracks), [maxTracks]);

  return (
    <section className="shared-music section">
      <motion.h2
        className="section-title"
        initial={{ opacity: 0, y: 30 }}
        whileInView={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8 }}
        viewport={{ once: true }}
      >
        Our Soundtrack
      </motion.h2>

      <motion.div
        className="music-stats"
        initial={{ opacity: 0 }}
        whileInView={{ opacity: 1 }}
        transition={{ duration: 0.8, delay: 0.2 }}
        viewport={{ once: true }}
      >
        <div className="music-stat">
          <span className="music-stat-number">{stats.spotify.total}</span>
          <span className="music-stat-label">Songs Shared</span>
        </div>
        <div className="music-stat">
          <span className="music-stat-number">{stats.spotify[`${person1Key}_shared`] || stats.spotify.jane_shared || 0}</span>
          <span className="music-stat-label">From {person1.name}</span>
        </div>
        <div className="music-stat">
          <span className="music-stat-number">{stats.spotify[`${person2Key}_shared`] || stats.spotify.john_shared || 0}</span>
          <span className="music-stat-label">From {person2.name}</span>
        </div>
      </motion.div>

      <MusicTimeline person1={person1} person2={person2} />

      <motion.div
        className="songs-section"
        initial={{ opacity: 0 }}
        whileInView={{ opacity: 1 }}
        transition={{ duration: 0.8 }}
        viewport={{ once: true }}
      >
        <h3 className="subsection-title">Our Songs</h3>
        <p className="scroll-hint">Scroll to explore {tracks.length} songs →</p>
        <div className="tracks-scroll-container">
          <div className="tracks-scroll">
            {tracks.map((track) => (
              <TrackCard key={track.id} track={track} />
            ))}
          </div>
        </div>
      </motion.div>
    </section>
  );
};

export default SharedMusic;
export { TrackCard };
