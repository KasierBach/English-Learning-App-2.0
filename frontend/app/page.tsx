'use client'

import { useState, useEffect } from 'react'
import { GraduationCap, BookOpen, Trophy, Users, Home as HomeIcon, Search } from 'lucide-react'
import AuthSection from './components/AuthSection'
import Dashboard from './components/Dashboard'
import LanguageToggle from './components/LanguageToggle'
import NotificationCenter from './components/NotificationCenter'
import CourseBrowser from './components/CourseBrowser'
import { User } from './types'
import { useTranslation } from './utils/translations'

export default function Home() {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true)
  const [currentPage, setCurrentPage] = useState<'home' | 'courses' | 'dashboard'>('home')
  const t = useTranslation()

  useEffect(() => {
    // Check if user is logged in
    const token = localStorage.getItem('token')
    const userData = localStorage.getItem('user')
    
    if (token && userData) {
      try {
        setUser(JSON.parse(userData))
      } catch (error) {
        localStorage.removeItem('token')
        localStorage.removeItem('user')
      }
    }
    setLoading(false)
  }, [])

  const handleLogin = (userData: User, token: string) => {
    setUser(userData)
    localStorage.setItem('token', token)
    localStorage.setItem('user', JSON.stringify(userData))
  }

  const handleLogout = () => {
    setUser(null)
    setCurrentPage('home')
    localStorage.removeItem('token')
    localStorage.removeItem('user')
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  return (
    <div className="min-h-screen">
      {/* Navigation */}
      <nav className="bg-blue-600 text-white shadow-lg">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <GraduationCap className="h-8 w-8" />
              <h1 className="text-2xl font-bold">{t.appName}</h1>
            </div>
            
            <div className="flex items-center space-x-4">
              {/* Navigation Menu */}
              {user && (
                <nav className="hidden md:flex items-center space-x-6">
                  <button
                    onClick={() => setCurrentPage('home')}
                    className={`flex items-center space-x-2 px-3 py-2 rounded-lg transition-colors ${
                      currentPage === 'home' ? 'bg-blue-700 text-white' : 'text-blue-100 hover:text-white hover:bg-blue-700'
                    }`}
                  >
                    <HomeIcon className="h-4 w-4" />
                    <span>Trang chủ</span>
                  </button>
                  
                  <button
                    onClick={() => setCurrentPage('courses')}
                    className={`flex items-center space-x-2 px-3 py-2 rounded-lg transition-colors ${
                      currentPage === 'courses' ? 'bg-blue-700 text-white' : 'text-blue-100 hover:text-white hover:bg-blue-700'
                    }`}
                  >
                    <Search className="h-4 w-4" />
                    <span>Khóa học</span>
                  </button>
                  
                  <button
                    onClick={() => setCurrentPage('dashboard')}
                    className={`flex items-center space-x-2 px-3 py-2 rounded-lg transition-colors ${
                      currentPage === 'dashboard' ? 'bg-blue-700 text-white' : 'text-blue-100 hover:text-white hover:bg-blue-700'
                    }`}
                  >
                    <BookOpen className="h-4 w-4" />
                    <span>Học tập</span>
                  </button>
                </nav>
              )}
              
              <LanguageToggle />
              
              {/* Notifications */}
              <NotificationCenter user={user} />
              
              {user ? (
                <div className="flex items-center space-x-4">
                  <span className="text-blue-100">{t.welcome}, {user.username}!</span>
                  <button
                    onClick={handleLogout}
                    className="bg-blue-700 hover:bg-blue-800 px-4 py-2 rounded-lg transition-colors"
                  >
                    {t.logout}
                  </button>
                </div>
              ) : (
                <div className="flex items-center space-x-2">
                  <span className="text-blue-100">Chào mừng bạn đến với ứng dụng học tiếng Anh!</span>
                </div>
              )}
            </div>
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <main>
        {!user ? (
          <div className="container mx-auto px-4 py-8">
            {/* Hero Section */}
            <div className="text-center mb-12">
              <h2 className="text-5xl font-bold text-gray-800 mb-4">
                {t.heroTitle}
              </h2>
              <p className="text-xl text-gray-600 mb-8">
                {t.heroSubtitle}
              </p>
              
              {/* Features */}
              <div className="grid md:grid-cols-3 gap-8 mb-12">
                <div className="text-center">
                  <BookOpen className="h-16 w-16 text-blue-600 mx-auto mb-4" />
                  <h3 className="text-xl font-semibold mb-2">{t.interactiveLearning}</h3>
                  <p className="text-gray-600">{t.interactiveLearningDesc}</p>
                </div>
                <div className="text-center">
                  <Trophy className="h-16 w-16 text-green-600 mx-auto mb-4" />
                  <h3 className="text-xl font-semibold mb-2">{t.quizYourself}</h3>
                  <p className="text-gray-600">{t.quizYourselfDesc}</p>
                </div>
                <div className="text-center">
                  <Users className="h-16 w-16 text-purple-600 mx-auto mb-4" />
                  <h3 className="text-xl font-semibold mb-2">{t.trackProgress}</h3>
                  <p className="text-gray-600">{t.trackProgressDesc}</p>
                </div>
              </div>
            </div>
            
            <AuthSection onLogin={handleLogin} />
          </div>
        ) : (
          <>
            {currentPage === 'home' && (
              <div className="container mx-auto px-4 py-8">
                <Dashboard user={user} />
              </div>
            )}
            
            {currentPage === 'courses' && (
              <CourseBrowser user={user} />
            )}
            
            {currentPage === 'dashboard' && (
              <div className="container mx-auto px-4 py-8">
                <Dashboard user={user} />
              </div>
            )}
          </>
        )}
      </main>
    </div>
  )
}
