import './App.css'
import { useSectionEnabled } from './context/ConfigContext'
import Hero from './components/Hero'
import ByTheNumbers from './components/ByTheNumbers'
import FirstMessages from './components/FirstMessages'
import Firsts from './components/Firsts'
import EmojiSection from './components/EmojiSection'
import WordCloud from './components/WordCloud'
import MessagePatterns from './components/MessagePatterns'
import ConversationInsights from './components/ConversationInsights'
import VoiceAndPoetry from './components/VoiceAndPoetry'
import SharedMusic from './components/SharedMusic'
import { MonthTimeline } from './components/month-timeline'
import PhotoGallery from './components/PhotoGallery'
import LookingForward from './components/LookingForward'

function App() {
  const isEnabled = useSectionEnabled

  return (
    <div className="app">
      {isEnabled('hero') && <Hero />}
      {isEnabled('by_the_numbers') && <ByTheNumbers />}
      {isEnabled('first_messages') && <FirstMessages />}
      {isEnabled('firsts') && <Firsts />}
      {isEnabled('emoji_section') && <EmojiSection />}
      {isEnabled('word_cloud') && <WordCloud />}
      {isEnabled('message_patterns') && <MessagePatterns />}
      {isEnabled('conversation_insights') && <ConversationInsights />}
      {isEnabled('voice_and_poetry') && <VoiceAndPoetry />}
      {isEnabled('shared_music') && <SharedMusic />}
      {isEnabled('month_timeline') && <MonthTimeline />}
      {isEnabled('photo_gallery') && <PhotoGallery />}
      {isEnabled('looking_forward') && <LookingForward />}
    </div>
  )
}

export default App
