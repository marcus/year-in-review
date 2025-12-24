import './App.css'
import { useSectionEnabled } from './context/ConfigContext'
import ErrorBoundary from './components/ErrorBoundary'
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
  return (
    <div className="app">
      <ErrorBoundary>{useSectionEnabled('hero') && <Hero />}</ErrorBoundary>
      <ErrorBoundary>{useSectionEnabled('by_the_numbers') && <ByTheNumbers />}</ErrorBoundary>
      <ErrorBoundary>{useSectionEnabled('first_messages') && <FirstMessages />}</ErrorBoundary>
      <ErrorBoundary>{useSectionEnabled('firsts') && <Firsts />}</ErrorBoundary>
      <ErrorBoundary>{useSectionEnabled('emoji_section') && <EmojiSection />}</ErrorBoundary>
      <ErrorBoundary>{useSectionEnabled('word_cloud') && <WordCloud />}</ErrorBoundary>
      <ErrorBoundary>{useSectionEnabled('message_patterns') && <MessagePatterns />}</ErrorBoundary>
      <ErrorBoundary>{useSectionEnabled('conversation_insights') && <ConversationInsights />}</ErrorBoundary>
      <ErrorBoundary>{useSectionEnabled('voice_and_poetry') && <VoiceAndPoetry />}</ErrorBoundary>
      <ErrorBoundary>{useSectionEnabled('shared_music') && <SharedMusic />}</ErrorBoundary>
      <ErrorBoundary>{useSectionEnabled('month_timeline') && <MonthTimeline />}</ErrorBoundary>
      <ErrorBoundary>{useSectionEnabled('photo_gallery') && <PhotoGallery />}</ErrorBoundary>
      <ErrorBoundary>{useSectionEnabled('looking_forward') && <LookingForward />}</ErrorBoundary>
    </div>
  )
}

export default App
