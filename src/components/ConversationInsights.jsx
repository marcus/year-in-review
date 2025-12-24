import React from 'react';
import { motion } from 'framer-motion';
import { useInView } from 'react-intersection-observer';
import { usePerson1, usePerson2 } from '../context/ConfigContext';
import stats from '../data/stats.json';
import './ConversationInsights.css';

// Sparkline Area Chart Component
const AreaSparkline = ({ data, color, gradientId, height = 80 }) => {
  const { ref, inView } = useInView({ triggerOnce: true, threshold: 0.2 });
  const maxVal = Math.max(...data.map(d => d.count), 1);
  const width = 280;
  const padding = 10;

  const points = data.map((d, i) => ({
    x: padding + (i / (data.length - 1)) * (width - 2 * padding),
    y: height - padding - (d.count / maxVal) * (height - 2 * padding)
  }));

  const linePath = points.reduce((path, point, i) => {
    if (i === 0) return `M ${point.x} ${point.y}`;
    const prev = points[i - 1];
    const cpx = (prev.x + point.x) / 2;
    return `${path} C ${cpx} ${prev.y}, ${cpx} ${point.y}, ${point.x} ${point.y}`;
  }, '');

  const areaPath = `${linePath} L ${points[points.length - 1].x} ${height - padding} L ${padding} ${height - padding} Z`;

  return (
    <svg ref={ref} width={width} height={height} className="area-sparkline">
      <defs>
        <linearGradient id={gradientId} x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" stopColor={color} stopOpacity="0.6" />
          <stop offset="100%" stopColor={color} stopOpacity="0.05" />
        </linearGradient>
      </defs>
      <motion.path
        d={areaPath}
        fill={`url(#${gradientId})`}
        initial={{ opacity: 0 }}
        animate={inView ? { opacity: 1 } : {}}
        transition={{ duration: 1 }}
      />
      <motion.path
        d={linePath}
        fill="none"
        stroke={color}
        strokeWidth="2.5"
        strokeLinecap="round"
        initial={{ pathLength: 0 }}
        animate={inView ? { pathLength: 1 } : {}}
        transition={{ duration: 1.5, ease: "easeInOut" }}
      />
      {points.map((point, i) => (
        data[i].count === maxVal && (
          <motion.circle
            key={i}
            cx={point.x}
            cy={point.y}
            r="5"
            fill={color}
            initial={{ scale: 0 }}
            animate={inView ? { scale: 1 } : {}}
            transition={{ duration: 0.3, delay: 1.2 }}
          />
        )
      ))}
    </svg>
  );
};

const GoodMorningTracker = () => {
  const { ref, inView } = useInView({ triggerOnce: true, threshold: 0.2 });
  const data = stats.greetings || { total: 0, by_month: [] };
  if (!data.by_month || data.by_month.length === 0) {
    return (
      <motion.div ref={ref} className="insight-card morning-card">
        <h3 className="insight-title">Good Morning!</h3>
        <p>No greeting data available</p>
      </motion.div>
    );
  }
  const peakMonth = data.by_month.reduce((max, m) => m.count > max.count ? m : max, data.by_month[0]);

  let runningTotal = 0;
  const cumulative = data.by_month.map(m => {
    runningTotal += m.count;
    return runningTotal;
  });

  return (
    <motion.div
      ref={ref}
      className="insight-card morning-card"
      initial={{ opacity: 0, y: 30 }}
      animate={inView ? { opacity: 1, y: 0 } : {}}
      transition={{ duration: 0.6 }}
    >
      <h3 className="insight-title">Good Morning!</h3>
      <div className="insight-big-number">{data.total}</div>
      <p className="insight-subtitle">morning greetings exchanged</p>

      <AreaSparkline
        data={data.by_month}
        color="#f59e0b"
        gradientId="morningGradient"
      />

      <div className="sparkline-labels">
        <span>{data.by_month[0]?.label}</span>
        <span>{data.by_month[data.by_month.length - 1]?.label}</span>
      </div>

      <p className="insight-fact">Peak: {peakMonth.label} ({peakMonth.count} mornings)</p>
    </motion.div>
  );
};

const LateNightTalks = () => {
  const { ref, inView } = useInView({ triggerOnce: true, threshold: 0.2 });
  const data = stats.late_night || { total: 0, by_hour: [], messages: [] };

  if (!data.by_hour || data.by_hour.length === 0) {
    return (
      <motion.div ref={ref} className="insight-card night-card">
        <h3 className="insight-title">Night Owls</h3>
        <p>No late night data available</p>
      </motion.div>
    );
  }

  const hourLabels = {
    23: '11pm',
    0: '12am',
    1: '1am',
    2: '2am',
    3: '3am',
    4: '4am'
  };

  const maxCount = Math.max(...data.by_hour.map(h => h.count));

  return (
    <motion.div
      ref={ref}
      className="insight-card night-card"
      initial={{ opacity: 0, y: 30 }}
      animate={inView ? { opacity: 1, y: 0 } : {}}
      transition={{ duration: 0.6, delay: 0.1 }}
    >
      <h3 className="insight-title">Night Owls</h3>
      <div className="insight-big-number">{data.total}</div>
      <p className="insight-subtitle">late night messages (11pm - 4am)</p>

      <div className="night-hours">
        {data.by_hour.map((hour, idx) => (
          <div key={idx} className="night-hour">
            <motion.div
              className="night-bar"
              initial={{ height: 0 }}
              animate={inView ? { height: `${(hour.count / maxCount) * 60}px` } : {}}
              transition={{ duration: 0.5, delay: idx * 0.1 }}
            />
            <span className="night-label">{hourLabels[hour.hour]}</span>
            <span className="night-count">{hour.count}</span>
          </div>
        ))}
      </div>

      {data.messages.length > 0 && (
        <div className="night-quote">
          <span className="quote-time">{data.messages[0].time}</span>
          <span className="quote-sender">{data.messages[0].sender}:</span>
          <span className="quote-text">"{data.messages[0].text.slice(0, 80)}..."</span>
        </div>
      )}
    </motion.div>
  );
};

const LoveOverTime = () => {
  const { ref, inView } = useInView({ triggerOnce: true, threshold: 0.2 });
  const data = stats.love_over_time;
  const peakMonth = data.by_month.reduce((max, m) => m.count > max.count ? m : max, data.by_month[0]);

  const avgPerDay = Math.round(data.total / 365);

  return (
    <motion.div
      ref={ref}
      className="insight-card love-card"
      initial={{ opacity: 0, y: 30 }}
      animate={inView ? { opacity: 1, y: 0 } : {}}
      transition={{ duration: 0.6, delay: 0.2 }}
    >
      <h3 className="insight-title">Love Over Time</h3>
      <div className="insight-big-number love-number">{data.total.toLocaleString()}</div>
      <p className="insight-subtitle">times "love" was shared</p>

      <AreaSparkline
        data={data.by_month}
        color="#ec4899"
        gradientId="loveGradient"
        height={90}
      />

      <div className="sparkline-labels">
        <span>{data.by_month[0]?.label}</span>
        <span>{data.by_month[data.by_month.length - 1]?.label}</span>
      </div>

      <div className="love-stats">
        <span className="love-stat">
          <strong>{peakMonth.count}</strong> in {peakMonth.label.split(' ')[0]}
        </span>
        <span className="love-stat">
          <strong>~{avgPerDay}</strong> per day
        </span>
      </div>
    </motion.div>
  );
};

const ResponseTimeStats = ({ person1, person2 }) => {
  const { ref, inView } = useInView({ triggerOnce: true, threshold: 0.2 });
  const data = stats.response_times;

  const formatTime = (minutes) => {
    if (minutes < 1) return '<1 min';
    if (minutes < 60) return `${Math.round(minutes)} min`;
    return `${Math.round(minutes / 60)} hr`;
  };

  // Get response times dynamically based on person names
  const person1Key = `${person1.name.toLowerCase()}_median_minutes`;
  const person2Key = `${person2.name.toLowerCase()}_median_minutes`;

  const person1Time = data[person1Key] || 0;
  const person2Time = data[person2Key] || 0;

  return (
    <motion.div
      ref={ref}
      className="insight-card response-card"
      initial={{ opacity: 0, y: 30 }}
      animate={inView ? { opacity: 1, y: 0 } : {}}
      transition={{ duration: 0.6, delay: 0.3 }}
    >
      <h3 className="insight-title">Response Time</h3>
      <p className="insight-subtitle-small">Median time to text back</p>

      <div className="response-comparison">
        <div className="response-person">
          <span className="response-name person1" style={{ color: person1.color }}>{person1.name}</span>
          <motion.div
            className="response-time-display"
            initial={{ scale: 0 }}
            animate={inView ? { scale: 1 } : {}}
            transition={{ duration: 0.4, delay: 0.4 }}
          >
            {formatTime(person1Time)}
          </motion.div>
        </div>

        <div className="response-vs">vs</div>

        <div className="response-person">
          <span className="response-name person2" style={{ color: person2.color }}>{person2.name}</span>
          <motion.div
            className="response-time-display"
            initial={{ scale: 0 }}
            animate={inView ? { scale: 1 } : {}}
            transition={{ duration: 0.4, delay: 0.5 }}
          >
            {formatTime(person2Time)}
          </motion.div>
        </div>
      </div>

      <p className="response-verdict">Both reply in about a minute!</p>
    </motion.div>
  );
};

const MessageLengthJourney = ({ person1, person2 }) => {
  const { ref, inView } = useInView({ triggerOnce: true, threshold: 0.2 });
  const data = stats.message_length;

  // Map to person-specific keys
  const person1Key = `${person1.name.toLowerCase()}_avg`;
  const person2Key = `${person2.name.toLowerCase()}_avg`;

  const maxLength = Math.max(...data.flatMap(m => [m[person1Key], m[person2Key]]));

  const firstMonthAvg = ((data[0][person1Key]) + (data[0][person2Key])) / 2;
  const lastMonthAvg = ((data[data.length - 1][person1Key]) + (data[data.length - 1][person2Key])) / 2;
  const trend = lastMonthAvg < firstMonthAvg ? 'shorter' : 'longer';

  return (
    <motion.div
      ref={ref}
      className="insight-card length-card"
      initial={{ opacity: 0, y: 30 }}
      animate={inView ? { opacity: 1, y: 0 } : {}}
      transition={{ duration: 0.6, delay: 0.4 }}
    >
      <h3 className="insight-title">Message Length</h3>
      <p className="insight-subtitle-small">Average characters per message</p>

      <div className="length-chart">
        {data.map((month, idx) => (
          <div key={idx} className="length-bar-group">
            <div className="length-bars">
              <motion.div
                className="length-bar person1"
                style={{ '--person-color': person1.color }}
                initial={{ height: 0 }}
                animate={inView ? { height: `${(((month[person1Key])) / maxLength) * 80}px` } : {}}
                transition={{ duration: 0.5, delay: idx * 0.04 }}
              />
              <motion.div
                className="length-bar person2"
                style={{ '--person-color': person2.color }}
                initial={{ height: 0 }}
                animate={inView ? { height: `${(((month[person2Key])) / maxLength) * 80}px` } : {}}
                transition={{ duration: 0.5, delay: idx * 0.04 + 0.1 }}
              />
            </div>
            <span className="length-label">{month.label.split(' ')[0]}</span>
          </div>
        ))}
      </div>

      <div className="length-legend">
        <span className="legend-item person1" style={{ '--person-color': person1.color }}>{person1.name}</span>
        <span className="legend-item person2" style={{ '--person-color': person2.color }}>{person2.name}</span>
      </div>
    </motion.div>
  );
};

const UniqueWords = ({ person1, person2 }) => {
  const { ref, inView } = useInView({ triggerOnce: true, threshold: 0.2 });
  const data = stats.unique_words;

  // Map person names to data keys
  const person1Key = person1.name.toLowerCase();
  const person2Key = person2.name.toLowerCase();

  return (
    <motion.div
      ref={ref}
      className="insight-card words-card"
      initial={{ opacity: 0, y: 30 }}
      animate={inView ? { opacity: 1, y: 0 } : {}}
      transition={{ duration: 0.6, delay: 0.5 }}
    >
      <h3 className="insight-title">Signature Words</h3>
      <p className="insight-subtitle-small">Words each person uses way more</p>

      <div className="unique-words-grid">
        <div className="unique-column">
          <h4 className="column-header person1" style={{ color: person1.color }}>{person1.name} says</h4>
          <div className="word-list">
            {(data[person1Key] || []).slice(0, 8).map((item, idx) => (
              <motion.span
                key={idx}
                className="word-tag person1"
                style={{ '--person-color': person1.color }}
                initial={{ opacity: 0, x: -20 }}
                animate={inView ? { opacity: 1, x: 0 } : {}}
                transition={{ duration: 0.3, delay: 0.6 + idx * 0.05 }}
              >
                {item.word}
                <span className="word-count">{item.count}</span>
              </motion.span>
            ))}
          </div>
        </div>

        <div className="unique-column">
          <h4 className="column-header person2" style={{ color: person2.color }}>{person2.name} says</h4>
          <div className="word-list">
            {(data[person2Key] || []).slice(0, 8).map((item, idx) => (
              <motion.span
                key={idx}
                className="word-tag person2"
                style={{ '--person-color': person2.color }}
                initial={{ opacity: 0, x: 20 }}
                animate={inView ? { opacity: 1, x: 0 } : {}}
                transition={{ duration: 0.3, delay: 0.6 + idx * 0.05 }}
              >
                {item.word}
                <span className="word-count">{item.count}</span>
              </motion.span>
            ))}
          </div>
        </div>
      </div>
    </motion.div>
  );
};

const ConversationInsights = () => {
  const person1 = usePerson1();
  const person2 = usePerson2();

  return (
    <section className="conversation-insights section">
      <motion.h2
        className="section-title"
        initial={{ opacity: 0, y: 30 }}
        whileInView={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8 }}
        viewport={{ once: true }}
      >
        Conversation Insights
      </motion.h2>

      <div className="insights-grid">
        <GoodMorningTracker />
        <LateNightTalks />
        <LoveOverTime />
        <ResponseTimeStats person1={person1} person2={person2} />
        <MessageLengthJourney person1={person1} person2={person2} />
        <UniqueWords person1={person1} person2={person2} />
      </div>
    </section>
  );
};

export default ConversationInsights;
