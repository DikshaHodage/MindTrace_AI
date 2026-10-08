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
  Sun,
  Moon,
} from "lucide-react";
import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { useTheme } from "../hooks/useTheme";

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
    <div className="flex h-screen overflow-hidden bg-surface-50">
      {/* Desktop sidebar */}
      <nav className="hidden lg:flex flex-col w-[260px] border-r border-surface-200 bg-white dark:bg-surface-100 shrink-0">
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
              className="fixed inset-0 bg-black/40 dark:bg-black/60 z-40 lg:hidden"
              onClick={() => setOpen(false)}
            />
            <motion.nav
              initial={{ x: -280 }}
              animate={{ x: 0 }}
              exit={{ x: -280 }}
              transition={{ type: "spring", damping: 26, stiffness: 300 }}
              className="fixed inset-y-0 left-0 w-[260px] z-50 bg-white dark:bg-surface-100 border-r border-surface-200 lg:hidden shadow-2xl"
            >
              <SidebarContent onClose={() => setOpen(false)} />
            </motion.nav>
          </>
        )}
      </AnimatePresence>

      {/* Main */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Mobile header */}
        <header className="lg:hidden flex items-center justify-between h-16 px-4 border-b border-surface-200 bg-white dark:bg-surface-100">
          <div className="flex items-center gap-3">
            <button onClick={() => setOpen(true)} className="text-surface-500 hover:text-surface-800 p-1">
              <Menu size={22} />
            </button>
            <Logo />
          </div>
          <ThemeToggle />
        </header>

        <main className="flex-1 overflow-y-auto">
          <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-10 py-8">
            <Outlet />
          </div>
        </main>
      </div>
    </div>
  );
}

function Logo() {
  return (
    <div className="flex items-center gap-2.5">
      <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-brand to-brand-dark flex items-center justify-center">
        <Brain size={18} className="text-white" />
      </div>
      <div className="flex flex-col">
        <span className="font-bold text-surface-900 text-sm leading-tight tracking-tight">MINDTRACE</span>
        <span className="text-[10px] text-surface-400 font-medium leading-tight">AI Platform</span>
      </div>
    </div>
  );
}

function ThemeToggle() {
  const { theme, toggle } = useTheme();
  return (
    <button
      onClick={toggle}
      className="relative w-14 h-7 rounded-full bg-surface-200 dark:bg-surface-300 transition-colors duration-300 flex items-center"
      title={`Switch to ${theme === "dark" ? "light" : "dark"} mode`}
    >
      <motion.div
        className="absolute w-5 h-5 rounded-full bg-white dark:bg-surface-100 shadow-md flex items-center justify-center"
        animate={{ x: theme === "dark" ? 30 : 4 }}
        transition={{ type: "spring", stiffness: 500, damping: 30 }}
      >
        {theme === "dark" ? (
          <Moon size={11} className="text-brand" />
        ) : (
          <Sun size={11} className="text-amber-500" />
        )}
      </motion.div>
    </button>
  );
}

function SidebarContent({ onClose }: { onClose?: () => void }) {
  return (
    <div className="flex flex-col h-full">
      <div className="flex items-center justify-between h-16 px-5 border-b border-surface-200">
        <Logo />
        {onClose ? (
          <button onClick={onClose} className="text-surface-400 hover:text-surface-700 lg:hidden p-1">
            <X size={20} />
          </button>
        ) : (
          <ThemeToggle />
        )}
      </div>

      <div className="flex-1 px-3 py-4 space-y-0.5 overflow-y-auto">
        {links.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            end={to === "/"}
            onClick={onClose}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2.5 rounded-xl text-[13px] font-medium transition-all duration-200 ${
                isActive
                  ? "bg-brand-50 dark:bg-brand/10 text-brand-600 dark:text-brand-light"
                  : "text-surface-500 hover:text-surface-800 hover:bg-surface-100 dark:hover:bg-surface-200"
              }`
            }
          >
            <Icon size={18} strokeWidth={1.8} />
            {label}
          </NavLink>
        ))}
      </div>

      <div className="px-5 py-4 border-t border-surface-200">
        <div className="flex items-center gap-2">
          <div className="w-2 h-2 rounded-full bg-mint animate-pulse" />
          <span className="text-[11px] text-surface-400">System Online</span>
        </div>
      </div>
    </div>
  );
}
