import React from 'react'
import { Routes, Route } from 'react-router-dom'
import { Toaster } from 'react-hot-toast'

// Components
import { Navbar } from './components/layout/Navbar'
import { Footer } from './components/layout/Footer'

// Pages
import HomePage from './pages/HomePage'
import TranslatePage from './pages/TranslatePage'
import HistoryPage from './pages/HistoryPage'
import AboutPage from './pages/AboutPage'

// Contexts
import { TranslationProvider } from './contexts/TranslationContext'

function App() {
  return (
    <TranslationProvider>
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex flex-col">
        <Navbar />
        
        <main className="flex-1">
          <Routes>
            <Route path="/" element={<HomePage />} />
            <Route path="/translate" element={<TranslatePage />} />
            <Route path="/history" element={<HistoryPage />} />
            <Route path="/about" element={<AboutPage />} />
          </Routes>
        </main>
        
        <Footer />
        
        {/* Toast notifications */}
        <Toaster
          position="top-right"
          toastOptions={{
            duration: 4000,
            style: {
              background: '#363636',
              color: '#fff',
            },
          }}
        />
      </div>
    </TranslationProvider>
  )
}

export default App
