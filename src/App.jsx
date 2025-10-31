import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import { AppProvider } from './context/AppContext'
import Layout from './components/Layout'
import Landing from './pages/Landing'
import OnboardingGender from './pages/OnboardingGender'
import OnboardingProfile from './pages/OnboardingProfile'
import Dashboard from './pages/Dashboard'
import Wardrobe from './pages/Wardrobe'
import Chatbot from './pages/Chatbot'
import Upload from './pages/Upload'

function App() {
  return (
    <AppProvider>
      <Router>
        <Routes>
          <Route path="/" element={<Landing />} />
          <Route path="/onboarding/gender" element={<OnboardingGender />} />
          <Route path="/onboarding/profile" element={<OnboardingProfile />} />
          <Route element={<Layout />}>
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/wardrobe" element={<Wardrobe />} />
            <Route path="/stylist" element={<Chatbot />} />
            <Route path="/upload" element={<Upload />} />
          </Route>
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </Router>
    </AppProvider>
  )
}

export default App

