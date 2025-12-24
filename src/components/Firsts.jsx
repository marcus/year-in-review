import { motion } from 'framer-motion';
import { useInView } from 'react-intersection-observer';
import { usePerson1, usePerson2, useSectionConfig } from '../context/ConfigContext';
import { useEffect, useState } from 'react';
import stats from '../data/stats.json';
import './Firsts.css';

const milestoneIcons = {
  first_i_love_you: '❤️',
  first_meeting: '👋',
  first_message: '💬',
  turning_point: '✨',
  anniversaries: '🎉',
  other_firsts: '✨',
};

const milestoneLabels = {
  first_i_love_you: 'First "I Love You"',
  first_meeting: 'First Meeting',
  first_message: 'First Message',
  turning_point: 'Turning Point',
  anniversaries: 'Milestones',
  other_firsts: 'Special Firsts',
};

const isReaction = (text) => {
  const reactionPrefixes = ['Loved "', 'Liked "', 'Disliked "', 'Laughed at "', 'Emphasized "', 'Questioned "', 'Reacted '];
  return reactionPrefixes.some((prefix) => text.startsWith(prefix));
};

const filterMilestones = (items) => {
  if (!items) return [];
  return items.filter((m) => !isReaction(m.text));
};

const TimelineItem = ({ milestone, type, index, person1, person2 }) => {
  const { ref, inView } = useInView({ triggerOnce: true, threshold: 0.3 });
  const isLeft = index % 2 === 0;
  const isPerson1 = milestone.sender === person1.name;
  const personColor = isPerson1 ? person1.color : person2.color;
  const senderClass = isPerson1 ? 'person1' : 'person2';

  return (
    <motion.div
      ref={ref}
      className={`timeline-item ${isLeft ? 'left' : 'right'}`}
      initial={{ opacity: 0, x: isLeft ? -50 : 50 }}
      animate={inView ? { opacity: 1, x: 0 } : {}}
      transition={{ duration: 0.6, delay: 0.1 }}
    >
      <div className="timeline-dot">{milestoneIcons[type]}</div>
      <div className={`timeline-card ${senderClass}`} style={{ '--person-color': personColor }}>
        <div className="timeline-header">
          <span className="timeline-type">{milestoneLabels[type]}</span>
          <span className="timeline-date">
            {new Date(milestone.date).toLocaleDateString('en-US', {
              month: 'short',
              day: 'numeric',
              year: 'numeric',
            })}
          </span>
        </div>
        <p className="timeline-text">{milestone.text}</p>
        <span className={`timeline-sender ${senderClass}`}>
          — {milestone.sender}
        </span>
      </div>
    </motion.div>
  );
};

const Firsts = () => {
  const person1 = usePerson1();
  const person2 = usePerson2();
  const sectionConfig = useSectionConfig('firsts');
  const [curatedMoments, setCuratedMoments] = useState([]);

  useEffect(() => {
    const loadCuratedContent = async () => {
      if (sectionConfig.curated_file) {
        try {
          const response = await fetch(sectionConfig.curated_file);
          const data = await response.json();
          setCuratedMoments(data);
        } catch (error) {
          console.error('Error loading curated content:', error);
          setCuratedMoments([]);
        }
      }
    };

    loadCuratedContent();
  }, [sectionConfig.curated_file]);

  const keyMilestones = [];

  // Add curated meaningful moments if available
  if (curatedMoments.length > 0) {
    curatedMoments.forEach((m) => {
      keyMilestones.push(m);
    });
  }

  const firstLove = filterMilestones(stats.milestones?.first_i_love_you || []);
  if (firstLove.length > 0) {
    keyMilestones.push({ ...firstLove[0], type: 'first_i_love_you' });
  }

  const firstMeeting = filterMilestones(stats.milestones?.first_meeting || []);
  if (firstMeeting.length > 0) {
    keyMilestones.push({ ...firstMeeting[0], type: 'first_meeting' });
  }

  const anniversaries = filterMilestones(stats.milestones?.anniversaries || []);
  if (anniversaries.length > 0) {
    keyMilestones.push({ ...anniversaries[0], type: 'anniversaries' });
  }

  keyMilestones.sort((a, b) => new Date(a.date) - new Date(b.date));

  const displayMilestones = keyMilestones.slice(0, 6);

  return (
    <section className="firsts section">
      <motion.h2
        className="section-title"
        initial={{ opacity: 0, y: 30 }}
        whileInView={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8 }}
        viewport={{ once: true }}
      >
        Our Firsts
      </motion.h2>

      <motion.p
        className="firsts-subtitle"
        initial={{ opacity: 0 }}
        whileInView={{ opacity: 1 }}
        transition={{ duration: 0.8, delay: 0.2 }}
        viewport={{ once: true }}
      >
        The moments that made us, us
      </motion.p>

      <div className="timeline">
        <div className="timeline-line" />
        {displayMilestones.map((milestone, idx) => (
          <TimelineItem
            key={idx}
            milestone={milestone}
            type={milestone.type}
            index={idx}
            person1={person1}
            person2={person2}
          />
        ))}
      </div>

      <motion.div
        className="first-message-highlight"
        initial={{ opacity: 0, y: 30 }}
        whileInView={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8 }}
        viewport={{ once: true }}
      >
        <h3>It All Started</h3>
        <p className="first-date">
          {new Date(stats.basic.date_range.start).toLocaleDateString('en-US', {
            weekday: 'long',
            month: 'long',
            day: 'numeric',
            year: 'numeric',
          })}
        </p>
        <p className="days-together">
          {stats.patterns.total_days_with_messages} days of conversation
        </p>
      </motion.div>
    </section>
  );
};

export default Firsts;
