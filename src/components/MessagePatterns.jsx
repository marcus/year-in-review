import { motion } from 'framer-motion';
import { useInView } from 'react-intersection-observer';
import { BarChart, Bar, XAxis, YAxis, ResponsiveContainer, Cell } from 'recharts';
import { usePerson1, usePerson2, useSectionConfig } from '../context/ConfigContext';
import stats from '../data/stats.json';
import './MessagePatterns.css';

const HourlyChart = ({ person1Color, person2Color }) => {
  const { ref, inView } = useInView({ triggerOnce: true, threshold: 0.2 });
  const data = stats.patterns.by_hour.map(h => ({
    hour: h.hour,
    count: h.count,
    label: h.hour === 0 ? '12am' : h.hour === 12 ? '12pm' : h.hour > 12 ? `${h.hour-12}pm` : `${h.hour}am`
  }));

  const maxCount = Math.max(...data.map(d => d.count));

  return (
    <motion.div
      ref={ref}
      className="chart-container"
      initial={{ opacity: 0, y: 30 }}
      animate={inView ? { opacity: 1, y: 0 } : {}}
      transition={{ duration: 0.8 }}
    >
      <h3 className="chart-title">When We Talk</h3>
      <p className="chart-subtitle">Messages by hour of day</p>
      <div className="chart-wrapper">
        <ResponsiveContainer width="100%" height={200}>
          <BarChart data={data} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
            <XAxis
              dataKey="label"
              tick={{ fill: '#B3B3B3', fontSize: 10 }}
              axisLine={{ stroke: '#252657' }}
              tickLine={false}
              interval={2}
            />
            <YAxis hide />
            <Bar dataKey="count" radius={[4, 4, 0, 0]}>
              {data.map((entry, index) => (
                <Cell
                  key={index}
                  fill={entry.count === maxCount ? person1Color : person2Color}
                  opacity={inView ? 0.8 + (entry.count / maxCount) * 0.2 : 0}
                />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
      <p className="chart-insight">
        Peak hours: <span className="highlight">4-8pm</span> - Evening conversations
      </p>
    </motion.div>
  );
};

const DayOfWeekChart = ({ person1Color, person2Color }) => {
  const { ref, inView } = useInView({ triggerOnce: true, threshold: 0.2 });
  const dayOrder = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
  const data = dayOrder.map(day => {
    const found = stats.patterns.by_day.find(d => d.day === day);
    return { day: day.slice(0, 3), count: found?.count || 0, fullDay: day };
  });

  const maxCount = Math.max(...data.map(d => d.count));

  return (
    <motion.div
      ref={ref}
      className="chart-container"
      initial={{ opacity: 0, y: 30 }}
      animate={inView ? { opacity: 1, y: 0 } : {}}
      transition={{ duration: 0.8, delay: 0.2 }}
    >
      <h3 className="chart-title">Days We Connect</h3>
      <p className="chart-subtitle">Messages by day of week</p>
      <div className="chart-wrapper">
        <ResponsiveContainer width="100%" height={200}>
          <BarChart data={data} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
            <XAxis
              dataKey="day"
              tick={{ fill: '#B3B3B3', fontSize: 12 }}
              axisLine={{ stroke: '#252657' }}
              tickLine={false}
            />
            <YAxis hide />
            <Bar dataKey="count" radius={[4, 4, 0, 0]}>
              {data.map((entry, index) => (
                <Cell
                  key={index}
                  fill={entry.count === maxCount ? person1Color : person2Color}
                  opacity={inView ? 0.8 + (entry.count / maxCount) * 0.2 : 0}
                />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
      <p className="chart-insight">
        Chattiest day: <span className="highlight">Monday</span> - Starting the week connected
      </p>
    </motion.div>
  );
};

const ConversationStats = ({ person1, person2, show_starters }) => {
  const { ref, inView } = useInView({ triggerOnce: true, threshold: 0.3 });
  const { conversation_starters, longest_streak_days, average_messages_per_day } = stats.patterns;

  // Get conversation starters for both people (handle both old and new structure)
  const person1Starters = conversation_starters[person1.name] || conversation_starters.Marcus || 0;
  const person2Starters = conversation_starters[person2.name] || conversation_starters.Bonnie || 0;
  const totalStarters = person1Starters + person2Starters;
  const person1Percent = totalStarters > 0 ? (person1Starters / totalStarters) * 100 : 50;

  return (
    <motion.div
      ref={ref}
      className="conversation-stats"
      initial={{ opacity: 0, y: 30 }}
      animate={inView ? { opacity: 1, y: 0 } : {}}
      transition={{ duration: 0.8, delay: 0.4 }}
    >
      <h3 className="chart-title">Conversation Dynamics</h3>

      <div className="stats-row">
        <div className="stat-item">
          <div className="stat-value">{longest_streak_days}</div>
          <div className="stat-desc">Day Streak</div>
        </div>
        <div className="stat-item">
          <div className="stat-value">{Math.round(average_messages_per_day)}</div>
          <div className="stat-desc">Avg Messages/Day</div>
        </div>
      </div>

      {show_starters && (
        <div className="starters-section">
          <p className="starters-title">Who starts the conversation?</p>
          <div className="starters-bar">
            <motion.div
              className="starters-person1"
              style={{ '--person-color': person1.color }}
              initial={{ width: 0 }}
              animate={inView ? { width: `${person1Percent}%` } : {}}
              transition={{ duration: 1, delay: 0.6 }}
            >
              <span>{person1.name} {person1Starters}</span>
            </motion.div>
            <motion.div
              className="starters-person2"
              style={{ '--person-color': person2.color }}
              initial={{ width: 0 }}
              animate={inView ? { width: `${100 - person1Percent}%` } : {}}
              transition={{ duration: 1, delay: 0.6 }}
            >
              <span>{person2.name} {person2Starters}</span>
            </motion.div>
          </div>
        </div>
      )}
    </motion.div>
  );
};

const MessagePatterns = () => {
  const person1 = usePerson1();
  const person2 = usePerson2();
  const sectionConfig = useSectionConfig('message_patterns');

  return (
    <section className="message-patterns section">
      <motion.h2
        className="section-title"
        initial={{ opacity: 0, y: 30 }}
        whileInView={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8 }}
        viewport={{ once: true }}
      >
        Our Messaging Rhythm
      </motion.h2>

      <div className="patterns-grid">
        <HourlyChart person1Color={person1.color} person2Color={person2.color} />
        <DayOfWeekChart person1Color={person1.color} person2Color={person2.color} />
        <ConversationStats
          person1={person1}
          person2={person2}
          show_starters={sectionConfig.show_starters !== false}
        />
      </div>
    </section>
  );
};

export default MessagePatterns;
