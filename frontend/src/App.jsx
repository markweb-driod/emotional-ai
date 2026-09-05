import React, { useState } from 'react';
import { AuthProvider, useAuth } from './context/AuthContext';
import Navbar from './components/common/Navbar';
import LandingPage from './pages/LandingPage';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import ChatPage from './pages/ChatPage';
import ResourcesPage from './pages/ResourcesPage';
import InsightsPage from './pages/InsightsPage';
import AdminDashboardPage from './pages/AdminDashboardPage';
import { Phone, ShieldAlert, X } from 'lucide-react';

function AppContent() {
  const { user, loading, isAdmin } = useAuth();
  const [activePage, setActivePage] = useState('landing');
  const [emergencyModalOpen, setEmergencyModalOpen] = useState(false);

  // Auto-switch to chat when user logs in if on landing/login
  React.useEffect(() => {
    if (user && (activePage === 'landing' || activePage === 'login' || activePage === 'register')) {
      setActivePage('chat');
    }
  }, [user]);

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50 text-xs text-slate-500">
        Loading SereneMind System...
      </div>
    );
  }

  return (
    <div className="min-h-screen flex flex-col bg-slate-50 text-slate-900">
      
      {/* Top Navigation */}
      <Navbar
        activePage={activePage}
        setActivePage={setActivePage}
        onOpenEmergencyModal={() => setEmergencyModalOpen(true)}
      />

      {/* Main View Router */}
      <div className="flex-1">
        {activePage === 'landing' && (
          <LandingPage
            onStartChat={() => setActivePage(user ? 'chat' : 'login')}
            onOpenResources={() => setActivePage('resources')}
            onGoToLogin={() => setActivePage('login')}
          />
        )}

        {activePage === 'login' && (
          <LoginPage
            onNavigateRegister={() => setActivePage('register')}
            onLoginSuccess={() => setActivePage('chat')}
          />
        )}

        {activePage === 'register' && (
          <RegisterPage
            onNavigateLogin={() => setActivePage('login')}
            onRegisterSuccess={() => setActivePage('chat')}
          />
        )}

        {activePage === 'chat' && (
          user ? (
            <ChatPage onOpenEmergency={() => setEmergencyModalOpen(true)} />
          ) : (
            <LoginPage
              onNavigateRegister={() => setActivePage('register')}
              onLoginSuccess={() => setActivePage('chat')}
            />
          )
        )}

        {activePage === 'resources' && <ResourcesPage />}

        {activePage === 'insights' && (
          user ? (
            <InsightsPage />
          ) : (
            <LoginPage
              onNavigateRegister={() => setActivePage('register')}
              onLoginSuccess={() => setActivePage('insights')}
            />
          )
        )}

        {activePage === 'admin' && (
          user && isAdmin ? (
            <AdminDashboardPage />
          ) : (
            <div className="max-w-md mx-auto my-16 p-6 bg-white rounded-2xl border border-slate-200 text-center">
              <ShieldAlert className="w-8 h-8 text-rose-600 mx-auto mb-2" />
              <h2 className="text-base font-bold text-slate-800">Administrative Access Required</h2>
              <p className="text-xs text-slate-500 mt-1">Please sign in using an authorized administrator credential.</p>
              <button
                onClick={() => setActivePage('login')}
                className="mt-4 px-4 py-2 rounded-xl bg-slate-900 text-white text-xs font-semibold"
              >
                Go to Sign In
              </button>
            </div>
          )
        )}
      </div>

      {/* Quick Emergency Floating / Modal */}
      {emergencyModalOpen && (
        <div className="fixed inset-0 z-50 bg-slate-900/60 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-md w-full p-6 shadow-2xl border border-rose-200 animate-in fade-in zoom-in-95 duration-150">
            <div className="flex items-start justify-between mb-4">
              <div className="flex items-center gap-2 text-rose-600">
                <ShieldAlert className="w-6 h-6" />
                <h3 className="font-bold text-base text-slate-900">Urgent Crisis Hotlines</h3>
              </div>
              <button
                onClick={() => setEmergencyModalOpen(false)}
                className="text-slate-400 hover:text-slate-600 p-1"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <p className="text-xs text-slate-600 leading-relaxed mb-4">
              If you or someone you are with is in immediate danger or feeling unable to keep safe, please call one of these free 24/7 services right now:
            </p>

            <div className="space-y-2 mb-4">
              <a
                href="tel:09080217555"
                className="flex items-center justify-between p-3 rounded-xl bg-rose-50 hover:bg-rose-100 border border-rose-200 text-rose-950 transition-colors"
              >
                <div>
                  <p className="text-xs font-bold">SURPIN Suicide Prevention Nigeria</p>
                  <p className="text-[11px] font-mono opacity-80 mt-0.5">09080217555 / 09034444551</p>
                </div>
                <span className="text-[10px] font-semibold px-2 py-1 rounded bg-rose-600 text-white">Call Now</span>
              </a>

              <a
                href="tel:08060101157"
                className="flex items-center justify-between p-3 rounded-xl bg-rose-50 hover:bg-rose-100 border border-rose-200 text-rose-950 transition-colors"
              >
                <div>
                  <p className="text-xs font-bold">MANI (Mentally Aware Nigeria)</p>
                  <p className="text-[11px] font-mono opacity-80 mt-0.5">08060101157 / 08091116264</p>
                </div>
                <span className="text-[10px] font-semibold px-2 py-1 rounded bg-rose-600 text-white">Call Now</span>
              </a>

              <a
                href="tel:112"
                className="flex items-center justify-between p-3 rounded-xl bg-slate-100 hover:bg-slate-200 border border-slate-300 text-slate-900 transition-colors"
              >
                <div>
                  <p className="text-xs font-bold">National Emergency Dispatch</p>
                  <p className="text-[11px] font-mono opacity-80 mt-0.5">Dial 112 (Toll-Free Nigeria)</p>
                </div>
                <span className="text-[10px] font-semibold px-2 py-1 rounded bg-slate-900 text-white">Call Now</span>
              </a>
            </div>

            <div className="flex justify-between items-center pt-2">
              <button
                onClick={() => {
                  setEmergencyModalOpen(false);
                  setActivePage('resources');
                }}
                className="text-xs font-semibold text-teal-700 hover:text-teal-800 underline"
              >
                View Full International Directory →
              </button>
              <button
                onClick={() => setEmergencyModalOpen(false)}
                className="px-3 py-1.5 rounded-lg bg-slate-200 hover:bg-slate-300 text-slate-800 text-xs font-medium"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Footer */}
      <footer className="bg-white border-t border-slate-200 py-4 text-center text-xs text-slate-400">
        <div className="max-w-7xl mx-auto px-4 flex flex-col sm:flex-row items-center justify-between gap-2">
          <span>SereneMind AI · Final-Year Research Project</span>
          <span>Dual-Layer ML + Deterministic Safety Escalation</span>
        </div>
      </footer>

    </div>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <AppContent />
    </AuthProvider>
  );
}
