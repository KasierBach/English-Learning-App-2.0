'use client'

import { useState } from 'react'
import { BookOpen, Clock, DollarSign, Star, Users } from 'lucide-react'

interface Course {
  id: number
  title: string
  description: string
  instructor_name: string
  price: number
  level: string
  thumbnail?: string
}

interface CourseCardProps {
  course: Course
  onEnroll?: (courseId: number) => void
  isEnrolled?: boolean
}

export default function CourseCard({ course, onEnroll, isEnrolled = false }: CourseCardProps) {
  const [isLoading, setIsLoading] = useState(false)

  const handleEnroll = async () => {
    if (!onEnroll) return
    setIsLoading(true)
    try {
      await onEnroll(course.id)
    } finally {
      setIsLoading(false)
    }
  }

  const getLevelColor = (level: string) => {
    switch (level) {
      case 'A1': return 'bg-green-100 text-green-800'
      case 'A2': return 'bg-blue-100 text-blue-800'
      case 'B1': return 'bg-yellow-100 text-yellow-800'
      case 'B2': return 'bg-orange-100 text-orange-800'
      case 'C1': return 'bg-red-100 text-red-800'
      case 'C2': return 'bg-purple-100 text-purple-800'
      default: return 'bg-gray-100 text-gray-800'
    }
  }

  return (
    <div className="bg-white rounded-xl shadow-lg hover:shadow-xl transition-all duration-300 overflow-hidden group">
      {/* Course Image */}
      <div className="relative h-48 bg-gradient-to-br from-blue-500 to-purple-600">
        {course.thumbnail ? (
          <img 
            src={course.thumbnail} 
            alt={course.title}
            className="w-full h-full object-cover"
          />
        ) : (
          <div className="flex items-center justify-center h-full">
            <BookOpen className="h-16 w-16 text-white opacity-80" />
          </div>
        )}
        
        {/* Level Badge */}
        <div className={`absolute top-4 left-4 px-3 py-1 rounded-full text-sm font-semibold ${getLevelColor(course.level)}`}>
          {course.level}
        </div>
        
        {/* Price Badge */}
        <div className="absolute top-4 right-4 bg-white rounded-full px-3 py-1 shadow-md">
          <span className="font-bold text-gray-800">
            {course.price === 0 ? 'Miễn phí' : `${course.price.toLocaleString()}đ`}
          </span>
        </div>
      </div>

      {/* Course Content */}
      <div className="p-6">
        <h3 className="text-xl font-bold text-gray-800 mb-2 group-hover:text-blue-600 transition-colors">
          {course.title}
        </h3>
        
        <p className="text-gray-600 mb-4 line-clamp-2">
          {course.description}
        </p>

        {/* Course Info */}
        <div className="flex items-center gap-4 mb-4 text-sm text-gray-500">
          <div className="flex items-center gap-1">
            <Users className="h-4 w-4" />
            <span>{course.instructor_name}</span>
          </div>
          
          <div className="flex items-center gap-1">
            <Star className="h-4 w-4 text-yellow-500" />
            <span>4.8</span>
          </div>
          
          <div className="flex items-center gap-1">
            <Clock className="h-4 w-4" />
            <span>2h 30m</span>
          </div>
        </div>

        {/* Action Button */}
        <button
          onClick={handleEnroll}
          disabled={isLoading || isEnrolled}
          className={`w-full py-3 px-4 rounded-lg font-semibold transition-all duration-200 ${
            isEnrolled
              ? 'bg-green-100 text-green-800 cursor-not-allowed'
              : 'bg-blue-600 hover:bg-blue-700 text-white shadow-md hover:shadow-lg transform hover:-translate-y-0.5'
          }`}
        >
          {isLoading ? (
            <div className="flex items-center justify-center gap-2">
              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
              <span>Đang xử lý...</span>
            </div>
          ) : isEnrolled ? (
            'Đã đăng ký'
          ) : (
            `${course.price === 0 ? 'Học miễn phí' : 'Đăng ký ngay'}`
          )}
        </button>
      </div>
    </div>
  )
}
