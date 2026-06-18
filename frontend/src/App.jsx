import { useState, useEffect } from 'react'
import axios from 'axios'

const API_BASE = '/api'

const styleOptions = [
  { value: 'Professional', label: '💼 Professional', desc: 'Formal, business-focused' },
  { value: 'Casual', label: '😊 Casual', desc: 'Friendly, conversational' },
  { value: 'Inspiring', label: '🔥 Inspiring', desc: 'Motivational, growth-focused' },
  { value: 'Educational', label: '📚 Educational', desc: 'Informative, tips & how-to' }
]

function App() {
  const [topic, setTopic] = useState('')
  const [style, setStyle] = useState('Professional')
  const [generatedPost, setGeneratedPost] = useState(null)
  const [loading, setLoading] = useState(false)
  const [posting, setPosting] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  
  const [linkedInCreds, setLinkedInCreds] = useState({ client_id: '', client_secret: '' })
  const [authUrl, setAuthUrl] = useState('')
  const [authCode, setAuthCode] = useState('')
  const [linkedInProfile, setLinkedInProfile] = useState(null)
  const [linkedInStatus, setLinkedInStatus] = useState(false)
  
  const [modelStatus, setModelStatus] = useState({ main_model: false, callback_model: false })
  const [history, setHistory] = useState([])
  const [stats, setStats] = useState({ total_generated: 0, total_posted: 0 })

  useEffect(() => {
    fetchModelStatus()
    fetchLinkedInStatus()
    fetchHistory()
    fetchStats()
    
    const interval = setInterval(() => {
      fetchModelStatus()
      fetchLinkedInStatus()
    }, 10000)
    
    return () => clearInterval(interval)
  }, [])

  const fetchModelStatus = async () => {
    try {
      const res = await axios.get(`${API_BASE}/models/status`)
      setModelStatus(res.data)
    } catch (err) {
      console.error(err)
    }
  }

  const fetchLinkedInStatus = async () => {
    try {
      const res = await axios.get(`${API_BASE}/linkedin/status`)
      setLinkedInStatus(res.data.authenticated)
      
      if (res.data.authenticated) {
        const profile = await axios.get(`${API_BASE}/linkedin/profile`)
        setLinkedInProfile(profile.data)
      }
    } catch (err) {
      console.error(err)
    }
  }

  const fetchHistory = async () => {
    try {
      const res = await axios.get(`${API_BASE}/history?limit=10`)
      setHistory(res.data.posts)
    } catch (err) {
      console.error(err)
    }
  }

  const fetchStats = async () => {
    try {
      const res = await axios.get(`${API_BASE}/stats`)
      setStats(res.data)
    } catch (err) {
      console.error(err)
    }
  }

  const generatePost = async () => {
    if (!topic.trim()) {
      setError('Please enter a topic for your post')
      return
    }

    setLoading(true)
    setError('')
    setSuccess('')

    try {
      const res = await axios.post(`${API_BASE}/generate`, {
        topic,
        style
      })
      setGeneratedPost(res.data)
      setSuccess('✨ Post generated successfully!')
      fetchHistory()
      fetchStats()
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to generate post. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const postToLinkedIn = async () => {
    if (!generatedPost) return

    setPosting(true)
    setError('')
    setSuccess('')

    try {
      const res = await axios.post(`${API_BASE}/linkedin/post`, {
        text: generatedPost.content
      })
      setSuccess(`🎉 Successfully posted to LinkedIn!`)
      fetchHistory()
      fetchStats()
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to post to LinkedIn')
    } finally {
      setPosting(false)
    }
  }

  const saveLinkedInCreds = async () => {
    if (!linkedInCreds.client_id || !linkedInCreds.client_secret) {
      setError('Please enter both Client ID and Client Secret')
      return
    }
    try {
      await axios.post(`${API_BASE}/linkedin/credentials`, linkedInCreds)
      const authRes = await axios.get(`${API_BASE}/linkedin/auth/url`)
      setAuthUrl(authRes.data.url)
      setSuccess('✅ Credentials saved! Click the link below to authorize.')
      setError('')
    } catch (err) {
      setError('Failed to save credentials')
    }
  }

  const completeAuth = async () => {
    if (!authCode.trim()) {
      setError('Please paste the authorization code')
      return
    }
    try {
      await axios.post(`${API_BASE}/linkedin/auth/callback`, { code: authCode })
      setSuccess('🎉 LinkedIn authenticated successfully!')
      setAuthUrl('')
      setAuthCode('')
      fetchLinkedInStatus()
      setError('')
    } catch (err) {
      setError('Authentication failed. Please check the code and try again.')
    }
  }

  const logoutLinkedIn = async () => {
    try {
      await axios.post(`${API_BASE}/linkedin/logout`)
      setLinkedInProfile(null)
      setLinkedInStatus(false)
      setSuccess('Logged out successfully')
    } catch (err) {
      console.error(err)
    }
  }

  return (
    <div className="app">
      <div className="sidebar">
        <div className="logo">
          <span className="logo-icon">💼</span>
          LinkMind AI
        </div>

        <div className="section">
          <div className="section-title">AI Model Status</div>
          <div className="model-status">
            <span className={`status-dot ${modelStatus.main_model ? 'ready' : 'loading'}`}></span>
            <span>TinyLlama 1.1B {modelStatus.main_model ? 'Ready' : 'Loading...'}</span>
          </div>
        </div>

        <div className="section">
          <div className="section-title">LinkedIn Connection</div>
          {linkedInStatus ? (
            <div className="card">
              <div className="connected-badge">
                <svg viewBox="0 0 24 24" fill="currentColor"><path d="M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41L9 16.17z"/></svg>
                <span style={{ color: '#3FB950', fontWeight: 600 }}>Connected</span>
              </div>
              <p style={{ fontSize: '0.9rem', color: 'var(--text)' }}>
                {linkedInProfile?.first_name} {linkedInProfile?.last_name}
              </p>
              <button className="btn btn-secondary" style={{ marginTop: '1rem', width: '100%' }} onClick={logoutLinkedIn}>
                🚪 Disconnect
              </button>
            </div>
          ) : (
            <div className="card">
              {!authUrl ? (
                <>
                  <div className="input-group">
                    <label>Client ID</label>
                    <input
                      type="text"
                      value={linkedInCreds.client_id}
                      onChange={(e) => setLinkedInCreds({ ...linkedInCreds, client_id: e.target.value })}
                      placeholder="Your LinkedIn App Client ID"
                    />
                  </div>
                  <div className="input-group">
                    <label>Client Secret</label>
                    <input
                      type="password"
                      value={linkedInCreds.client_secret}
                      onChange={(e) => setLinkedInCreds({ ...linkedInCreds, client_secret: e.target.value })}
                      placeholder="Your LinkedIn App Client Secret"
                    />
                  </div>
                  <button className="btn btn-primary btn-block" onClick={saveLinkedInCreds}>
                    🔐 Save & Connect
                  </button>
                </>
              ) : (
                <>
                  <a href={authUrl} className="auth-link" target="_blank" rel="noopener noreferrer">
                    🔗 Authorize with LinkedIn
                  </a>
                  <div className="input-group" style={{ marginTop: '1rem' }}>
                    <label>Authorization Code</label>
                    <input
                      type="text"
                      value={authCode}
                      onChange={(e) => setAuthCode(e.target.value)}
                      placeholder="Paste code from redirect URL"
                    />
                  </div>
                  <button className="btn btn-primary btn-block" onClick={completeAuth}>
                    ✅ Complete Auth
                  </button>
                </>
              )}
            </div>
          )}
        </div>

        <div className="section">
          <div className="section-title">Your Stats</div>
          <div className="stats-grid">
            <div className="stat-card">
              <div className="stat-value">{stats.total_generated}</div>
              <div className="stat-label">Posts Created</div>
            </div>
            <div className="stat-card">
              <div className="stat-value">{stats.total_posted}</div>
              <div className="stat-label">Posted</div>
            </div>
          </div>
        </div>

        <div className="section">
          <div className="section-title">Recent Posts</div>
          {history.length === 0 ? (
            <p style={{ color: 'var(--text-dim)', fontSize: '0.85rem' }}>No posts yet. Create your first!</p>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
              {history.slice(0, 5).map((post) => (
                <div key={post.id} className="history-item" onClick={() => setGeneratedPost({ content: post.content, callback_summary: '', elapsed_seconds: 0 })}>
                  <div className="history-topic">{post.topic.slice(0, 35)}{post.topic.length > 35 ? '...' : ''}</div>
                  <div className="history-meta">
                    {post.style} • {post.posted ? '✅ Posted' : '📝 Draft'}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      <div className="main">
        <div className="header">
          <h1>Create LinkedIn Post</h1>
          <p>Generate engaging posts with AI in seconds</p>
          <div className="header-badge">
            ⚡ Powered by TinyLlama 1.1B
          </div>
        </div>

        <div className="card">
          <div className="input-group">
            <label>What do you want to post about?</label>
            <textarea
              rows={4}
              value={topic}
              onChange={(e) => setTopic(e.target.value)}
              placeholder="e.g., Just launched a new AI feature that helps developers write better code..."
            />
          </div>

          <div className="input-group">
            <label>Select Post Style</label>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '0.75rem' }}>
              {styleOptions.map((option) => (
                <div
                  key={option.value}
                  onClick={() => setStyle(option.value)}
                  style={{
                    padding: '0.75rem 1rem',
                    borderRadius: 'var(--radius-md)',
                    border: style === option.value ? '2px solid var(--primary)' : '1px solid var(--border)',
                    background: style === option.value ? 'var(--accent-dim)' : 'var(--background)',
                    cursor: 'pointer',
                    transition: 'all 0.2s'
                  }}
                >
                  <div style={{ fontWeight: 600, fontSize: '0.9rem' }}>{option.value}</div>
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-dim)' }}>{option.desc}</div>
                </div>
              ))}
            </div>
          </div>

          <button
            className={`btn btn-primary btn-block ${loading ? 'btn-loading' : ''}`}
            onClick={generatePost}
            disabled={loading || !topic.trim()}
          >
            {loading ? 'Generating...' : '✨ Generate Post'}
          </button>
        </div>

        {error && <div className="error-message">⚠️ {error}</div>}
        {success && <div className="success-message">✓ {success}</div>}

        {generatedPost && (
          <div className="post-card">
            <div className="post-header">
              <span className="post-label">Generated Post</span>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-dim)' }}>{style}</span>
            </div>
            <div style={{ lineHeight: 1.7 }}>{generatedPost.content}</div>
            {(generatedPost.callback_summary || generatedPost.elapsed_seconds) && (
              <div className="post-meta">
                {generatedPost.elapsed_seconds > 0 && (
                  <span style={{ fontSize: '0.8rem', color: 'var(--text-dim)' }}>
                    ⏱️ Generated in {generatedPost.elapsed_seconds}s
                  </span>
                )}
                {generatedPost.callback_summary && (
                  <span style={{ fontSize: '0.8rem', color: 'var(--text-dim)' }}>
                    ✨ {generatedPost.callback_summary}
                  </span>
                )}
              </div>
            )}
          </div>
        )}

        {generatedPost && (
          <div className="post-actions">
            {linkedInStatus ? (
              <button
                className={`btn btn-success ${posting ? 'btn-loading' : ''}`}
                onClick={postToLinkedIn}
                disabled={posting}
              >
                {posting ? 'Posting...' : '📤 Post to LinkedIn'}
              </button>
            ) : (
              <button className="btn btn-secondary" disabled>
                ⚠️ Connect LinkedIn to Post
              </button>
            )}
            <button className="btn btn-secondary" onClick={() => {
              setGeneratedPost(null)
              setTopic('')
            }}>
              🗑️ Clear
            </button>
            <button className="btn btn-secondary" onClick={() => {
              navigator.clipboard.writeText(generatedPost.content)
              setSuccess('📋 Copied to clipboard!')
            }}>
              📋 Copy
            </button>
          </div>
        )}

        <div className="tip-card" style={{ marginTop: '2rem' }}>
          <h4>💡 Tips for great posts</h4>
          <p>
            • Be specific about your topic and add context<br/>
            • Share personal experiences or insights<br/>
            • End with a question to encourage engagement<br/>
            • Use relevant hashtags (3-5 work best)
          </p>
        </div>
      </div>
    </div>
  )
}

export default App