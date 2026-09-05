import React from 'react';
import { useAuth } from '../../context/AuthContext';
import { HeartPulse, MessageSquare, BookOpen, BarChart3, ShieldAlert, LogOut, User as UserIcon, LogIn } from 'lucide-react';

export default function Navbar({ activePage, setActivePage, onOpenEmergencyModal }) {
  const { user, logout, isAdmin } = useAuth();

  return (
    <header className="bg-white border-b border-slate-200 sticky top-0 z-40 shadow-xs">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        
        {/* Brand Logo */}
        <div 
          onClick={() => setActivePage(user ? 'chat' : 'landing')} 
          className="flex items-center gap-2.5 cursor-pointer select-none"
        >
          <div className="w-10 h-10 rounded-xl bg-teal-600 flex items-center justify-center text-white shadow-sm">
            <HeartPulse className="w-6 h-6" />
          </div>
          <div>
            <span className="font-bold text-lg text-slate-800 tracking-tight flex items-center gap-1.5">
              SereneMind <span className="text-xs font-semibold px-2 py-0.5 rounded-full bg-teal-50 text-teal-700 border border-teal-200">AI</span>
            </span>
            <p className="text-[11px] text-slate-500 hidden sm:block">Well-Being & Crisis Intervention</p>
          </div>
        </div>

        {/* Navigation Links */}
        <nav className="flex items-center gap-1 sm:gap-2">
          {user ? (
            <>
              <button
                onClick={() => setActivePage('chat')}
                className={`px-3 py-1.5 rounded-lg text-sm font-medium flex items-center gap-1.5 transition-colors ${
                  activePage === 'chat'
                    ? 'bg-teal-50 text-teal-700'
                    : 'text-slate-600 hover:text-slate-900 hover:bg-slate-100'
                }`}
              >
                <MessageSquare className="w-4 h-4" />
                <span className="hidden md:inline">Support Chat</span>
              </button>

              <button
                onClick={() => setActivePage('insights')}
                className={`px-3 py-1.5 rounded-lg text-sm font-medium flex items-center gap-1.5 transition-colors ${
                  activePage === 'insights'
                    ? 'bg-teal-50 text-teal-700'
                    : 'text-slate-600 hover:text-slate-900 hover:bg-slate-100'
                }`}
              >
                <BarChart3 className="w-4 h-4" />
                <span className="hidden md:inline">Well-Being Insights</span>
              </button>

              <button
                onClick={() => setActivePage('resources')}
                className={`px-3 py-1.5 rounded-lg text-sm font-medium flex items-center gap-1.5 transition-colors ${
                  activePage === 'resources'
                    ? 'bg-teal-50 text-teal-700'
                    : 'text-slate-600 hover:text-slate-900 hover:bg-slate-100'
                }`}
              >
                <BookOpen className="w-4 h-4" />
                <span className="hidden md:inline">Helpline Directory</span>
              </button>

              {isAdmin && (
                <button
                  onClick={() => setActivePage('admin')}
                  className={`px-3 py-1.5 rounded-lg text-sm font-medium flex items-center gap-1.5 transition-colors ${
                    activePage === 'admin'
                      ? 'bg-rose-50 text-rose-700 border border-rose-200'
                      : 'text-rose-600 hover:text-rose-800 hover:bg-rose-50'
                  }`}
                >
                  <ShieldAlert className="w-4 h-4" />
                  <span>Admin Portal</span>
                </button>
              )}
            </>
          ) : (
            <>
              <button
                onClick={() => setActivePage('landing')}
                className={`px-3 py-1.5 rounded-lg text-sm font-medium ${
                  activePage === 'landing' ? 'text-teal-700 font-semibold' : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                About System
              </button>
              <button
                onClick={() => setActivePage('resources')}
                className={`px-3 py-1.5 rounded-lg text-sm font-medium ${
                  activePage === 'resources' ? 'text-teal-700 font-semibold' : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                Crisis Helplines
              </button>
            </>
          )}

          {/* Quick Emergency Button */}
          <button
            onClick={onOpenEmergencyModal}
            className="ml-2 px-3 py-1.5 rounded-lg bg-rose-600 hover:bg-rose-700 text-white text-xs font-semibold tracking-wide flex items-center gap-1.5 transition-all shadow-xs animate-pulse hover:animate-none"
          >
            <ShieldAlert className="w-3.5 h-3.5" />
            <span>Crisis Help</span>
          </button>

          {/* User Account / Login */}
          <div className="ml-2 pl-2 border-l border-slate-200 flex items-center gap-2">
            {user ? (
              <div className="flex items-center gap-2">
                <span className="text-xs text-slate-500 hidden lg:inline-block max-w-[130px] truncate font-medium">
                  {user.email}
                </span>
                <button
                  onClick={logout}
                  title="Sign Out"
                  className="p-1.5 rounded-lg text-slate-500 hover:text-slate-700 hover:bg-slate-100 transition-colors"
                >
                  <LogOut className="w-4 h-4" />
                </button>
              </div>
            ) : (
              <button
                onClick={() => setActivePage('login')}
                className="px-3 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-white text-xs font-semibold flex items-center gap-1.5 transition-all"
              >
                <LogIn className="w-3.5 h-3.5" />
                <span>Sign In</span>
              </button>
            )}
          </div>

        </nav>
      </div>
    </header>
  );
}
