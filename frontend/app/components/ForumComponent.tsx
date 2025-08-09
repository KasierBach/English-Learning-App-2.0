'use client'

import { useState, useEffect } from 'react'
import { MessageSquare, Plus, User, Clock, Reply } from 'lucide-react'

interface Forum {
  id: number
  course_id: number
  title: string
  description: string
}

interface Post {
  id: number
  forum_id: number
  user_id: number
  title: string
  content: string
  parent_id?: number
  created_at: string
  username: string
}

interface ForumComponentProps {
  courseId: number
  user?: any
}

export default function ForumComponent({ courseId, user }: ForumComponentProps) {
  const [forums, setForums] = useState<Forum[]>([])
  const [selectedForum, setSelectedForum] = useState<Forum | null>(null)
  const [posts, setPosts] = useState<Post[]>([])
  const [loading, setLoading] = useState(true)
  const [showNewPostForm, setShowNewPostForm] = useState(false)
  const [newPost, setNewPost] = useState({ title: '', content: '' })

  useEffect(() => {
    fetchForums()
  }, [courseId])

  useEffect(() => {
    if (selectedForum) {
      fetchPosts(selectedForum.id)
    }
  }, [selectedForum])

  const fetchForums = async () => {
    try {
      const response = await fetch(`http://localhost:5000/api/courses/${courseId}/forums`)
      if (response.ok) {
        const data = await response.json()
        setForums(data)
        if (data.length > 0) {
          setSelectedForum(data[0])
        }
      }
    } catch (error) {
      console.error('Error fetching forums:', error)
    } finally {
      setLoading(false)
    }
  }

  const fetchPosts = async (forumId: number) => {
    try {
      const response = await fetch(`http://localhost:5000/api/forums/${forumId}/posts`)
      if (response.ok) {
        const data = await response.json()
        setPosts(data)
      }
    } catch (error) {
      console.error('Error fetching posts:', error)
    }
  }

  const handleCreatePost = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!user || !selectedForum) return

    try {
      const token = localStorage.getItem('token')
      const response = await fetch(`http://localhost:5000/api/forums/${selectedForum.id}/posts`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(newPost)
      })

      if (response.ok) {
        setNewPost({ title: '', content: '' })
        setShowNewPostForm(false)
        fetchPosts(selectedForum.id)
      }
    } catch (error) {
      console.error('Error creating post:', error)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center py-8">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  if (forums.length === 0) {
    return (
      <div className="text-center py-8 text-gray-500">
        <MessageSquare className="h-12 w-12 mx-auto mb-4 text-gray-300" />
        <p>Chưa có forum nào cho khóa học này</p>
      </div>
    )
  }

  return (
    <div className="bg-white rounded-xl shadow-lg">
      {/* Forum Header */}
      <div className="border-b border-gray-200 p-6">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-2xl font-bold text-gray-800 mb-2">
              {selectedForum?.title}
            </h3>
            <p className="text-gray-600">{selectedForum?.description}</p>
          </div>
          
          {user && (
            <button
              onClick={() => setShowNewPostForm(true)}
              className="flex items-center space-x-2 bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg transition-colors"
            >
              <Plus className="h-4 w-4" />
              <span>Tạo bài viết</span>
            </button>
          )}
        </div>
      </div>

      {/* New Post Form */}
      {showNewPostForm && (
        <div className="border-b border-gray-200 p-6 bg-gray-50">
          <form onSubmit={handleCreatePost} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Tiêu đề
              </label>
              <input
                type="text"
                value={newPost.title}
                onChange={(e) => setNewPost({ ...newPost, title: e.target.value })}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                required
              />
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Nội dung
              </label>
              <textarea
                value={newPost.content}
                onChange={(e) => setNewPost({ ...newPost, content: e.target.value })}
                rows={4}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                required
              />
            </div>
            
            <div className="flex space-x-3">
              <button
                type="submit"
                className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg transition-colors"
              >
                Đăng bài
              </button>
              <button
                type="button"
                onClick={() => setShowNewPostForm(false)}
                className="bg-gray-300 hover:bg-gray-400 text-gray-700 px-4 py-2 rounded-lg transition-colors"
              >
                Hủy
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Posts List */}
      <div className="divide-y divide-gray-200">
        {posts.length === 0 ? (
          <div className="text-center py-8 text-gray-500">
            <MessageSquare className="h-12 w-12 mx-auto mb-4 text-gray-300" />
            <p>Chưa có bài viết nào trong forum này</p>
            {user && (
              <button
                onClick={() => setShowNewPostForm(true)}
                className="mt-4 text-blue-600 hover:text-blue-800"
              >
                Hãy là người đầu tiên đăng bài!
              </button>
            )}
          </div>
        ) : (
          posts.map((post) => (
            <div key={post.id} className="p-6 hover:bg-gray-50 transition-colors">
              <div className="flex items-start space-x-4">
                {/* Avatar */}
                <div className="flex-shrink-0">
                  <div className="h-10 w-10 rounded-full bg-blue-500 flex items-center justify-center">
                    <User className="h-6 w-6 text-white" />
                  </div>
                </div>
                
                {/* Post Content */}
                <div className="flex-1 min-w-0">
                  <div className="flex items-center space-x-2 mb-2">
                    <h4 className="text-lg font-semibold text-gray-900">
                      {post.title}
                    </h4>
                  </div>
                  
                  <div className="flex items-center space-x-4 text-sm text-gray-500 mb-3">
                    <span className="flex items-center space-x-1">
                      <User className="h-4 w-4" />
                      <span>{post.username}</span>
                    </span>
                    <span className="flex items-center space-x-1">
                      <Clock className="h-4 w-4" />
                      <span>
                        {new Date(post.created_at).toLocaleDateString('vi-VN', {
                          day: '2-digit',
                          month: '2-digit',
                          year: 'numeric',
                          hour: '2-digit',
                          minute: '2-digit'
                        })}
                      </span>
                    </span>
                  </div>
                  
                  <p className="text-gray-700 mb-4 whitespace-pre-wrap">
                    {post.content}
                  </p>
                  
                  {/* Actions */}
                  <div className="flex items-center space-x-4">
                    <button className="flex items-center space-x-1 text-gray-500 hover:text-blue-600 transition-colors">
                      <Reply className="h-4 w-4" />
                      <span>Trả lời</span>
                    </button>
                  </div>
                </div>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  )
}
