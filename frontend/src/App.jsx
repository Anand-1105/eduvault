// App.jsx — Root router with protected routes
import { useEffect } from 'react'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from './store/authStore'

import Login from './pages/Login'
import Welcome from './pages/Welcome'
import Dashboard from './pages/Dashboard'
import Documents from './pages/Documents'
import NewQuestionnaire from './pages/NewQuestionnaire'
import ReviewPage from './pages/ReviewPage'
import Profile from './pages/Profile'
import Upgrade from './pages/Upgrade'
import Layout from './components/Layout'

function PrivateRoute({ children }) {
    const { user, loading } = useAuthStore()
    if (loading) return (
        <div className="min-h-screen flex items-center justify-center">
            <div className="w-8 h-8 border-2 border-accent border-t-transparent rounded-full animate-spin" />
        </div>
    )
    return user ? children : <Navigate to="/login" replace />
}

export default function App() {
    const init = useAuthStore((s) => s.init)
    useEffect(() => { init() }, [init])

    return (
        <BrowserRouter>
            <Routes>
                <Route path="/login" element={<Login />} />
                {/* Welcome — full screen, no Layout nav bar */}
                <Route path="/welcome" element={<PrivateRoute><Welcome /></PrivateRoute>} />
                <Route path="/" element={<PrivateRoute><Layout /></PrivateRoute>}>
                    <Route index element={<Dashboard />} />
                    <Route path="docs" element={<Documents />} />
                    <Route path="questionnaires/new" element={<NewQuestionnaire />} />
                    <Route path="questionnaires/:id/review" element={<ReviewPage />} />
                    <Route path="profile" element={<Profile />} />
                    <Route path="upgrade" element={<Upgrade />} />
                </Route>
                <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
        </BrowserRouter>
    )
}
