import { NavLink, Outlet } from "react-router-dom";
import {
  LayoutDashboard,
  Search,
  History,
  BookOpen,
  Info,
  Play,
  Settings,
  Brain,
  Menu,
  X,
} from "lucide-react";
import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";

const links = [
  { to: "/", icon: LayoutDashboard, label: "Dashboard" },
  { to: "/analyze", icon: Search, label: "Analyze" },
  { to: "/history", icon: History, label: "History" },
  { to: "/techniques", icon: BookOpen, label: "Techniques" },
  { to: "/how-it-works", icon: Info, label: "How It Works" },
  { to: "/demo", icon: Play, label: "Demo Mode" },
  { to: "/settings", icon: Settings, label: "Settings" },
] as const;

export default function Layout() {
  const [open, setOpen] = useState(false);

  return (
    <div className="flex h-screen overflow-hidden">
      {/* Desktop sidebar */}
      <nav className="hidden lg:flex flex-col w-60 border-r border-ink-700 bg-ink-900/60 backdrop-blur-sm shrink-0">
        <SidebarContent />
      </nav>

      {/* Mobile overlay */}
      <AnimatePresence>
        {open && (
          <>
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="fixed inset-0 bg-black/60 z-40 lg:hidden"
              onClick={() => setOpen(false)}
            />
            <motion.nav
              initial={{ x: -260 }}
              animate={{ x: 0 }}
              exit={{ x: -260 }}
              transition={{ type: "spring", damping: 26, stiffness: 300 }}
              className="fixed inset-y-0 left-0 w-60 z-50 bg-ink-900 border-r border-ink-700 lg:hidden"
            >
              <SidebarContent onClose={() => setOpen(false)} />
            </motion.nav>
          </>
        )}
      </AnimatePresence>

      {/* Main */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Mobile header */}
        <header className="lg:hidden flex items-center gap-3 h-14 px-4 border-b border-ink-700 bg-ink-900/60 backdrop-blur-sm">
          <button onClick={() => setOpen(true)} className="text-gray-400 hover:text-white">
            <Menu size={22} />
          </button>
          <div className="flex items-center gap-2">
            <Brain size={20} className="text-accent" />
            <span className="font-bold text-white tracking-tight">MINDTRACE</span>
          </div>
        </header>

        <main className="flex-1 overflow-y-auto px-4 sm:px-6 lg:px-8 py-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}

function SidebarContent({ onClose }: { onClose?: () => void }) {
  return (
    <div className="flex flex-col h-full">
      <div className="flex items-center justify-between h-16 px-5">
        <div className="flex items-center gap-2.5">
          <Brain size={24} className="text-accent" />
          <span className="font-extrabold text-white text-lg tracking-tight">MINDTRACE</span>
        </div>
        {onClose && (
          <button onClick={onClose} className="text-gray-400 hover:text-white lg:hidden">
            <X size={20} />
          </button>
        )}
      </div>

      <div className="flex-1 px-3 py-2 space-y-0.5">
        {links.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            end={to === "/"}
            onClick={onClose}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                isActive
                  ? "bg-accent/10 text-accent"
                  : "text-gray-400 hover:text-gray-200 hover:bg-ink-800"
              }`
            }
          >
            <Icon size={18} />
            {label}
          </NavLink>
        ))}
      </div>

      <div className="px-5 py-4 border-t border-ink-700">
        <p className="text-[11px] text-gray-500 leading-relaxed">
          Communication Intelligence Platform
        </p>
      </div>
    </div>
  );
}
