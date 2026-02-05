import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { 
  LayoutDashboard, 
  Ticket, 
  Activity, 
  Settings, 
  Bell, 
  Search,
  CheckCircle2,
  Clock,
  AlertTriangle,
  MessageSquare,
  Mail,
  MoreVertical,
  Plus
} from 'lucide-react';
import { clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

// Helper for tailwind classes
function cn(...inputs) {
  return twMerge(clsx(inputs));
}

const API_BASE_URL = 'http://localhost:8000';

function App() {
  const [tickets, setTickets] = useState([]);
  const [stats, setStats] = useState({ total: 0, open: 0, resolved: 0, high_priority: 0 });
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('overview');


  const fetchData = async () => {
    try {
      const ticketsRes = await axios.get(`${API_BASE_URL}/tickets`);
      const statsRes = await axios.get(`${API_BASE_URL}/stats`);
      const logsRes = await axios.get(`${API_BASE_URL}/logs`);
      
      setTickets(ticketsRes.data);
      setStats(statsRes.data);
      setLogs(logsRes.data);
      setLoading(false);
    } catch (error) {
      console.error("Error fetching data:", error);
    }
  };

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 3000); // Poll every 3 seconds
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="flex h-screen bg-[#F8FAFC]">
      {/* Sidebar */}
      <aside className="w-64 bg-white border-r border-slate-200 flex flex-col">
        <div className="p-6">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-indigo-600 rounded-lg flex items-center justify-center">
              <Ticket className="text-white" size={24} />
            </div>
            <h1 className="text-xl font-bold tracking-tight">NexusAgent</h1>
          </div>
        </div>

        <nav className="flex-1 px-4 space-y-1">
          <NavItem 
            icon={<LayoutDashboard size={20} />} 
            label="Overview" 
            active={activeTab === 'overview'} 
            onClick={() => setActiveTab('overview')}
          />
          <NavItem 
            icon={<Ticket size={20} />} 
            label="All Tickets" 
            active={activeTab === 'tickets'} 
            onClick={() => setActiveTab('tickets')}
          />
          <NavItem 
            icon={<Activity size={20} />} 
            label="System Logs" 
            active={activeTab === 'logs'} 
            onClick={() => setActiveTab('logs')}
          />
          <NavItem 
            icon={<Settings size={20} />} 
            label="Settings" 
            active={activeTab === 'settings'} 
            onClick={() => setActiveTab('settings')}
          />
        </nav>

        <div className="p-4 mt-auto">
          <div className="p-4 bg-indigo-50 rounded-xl">
            <p className="text-xs font-semibold text-indigo-600 uppercase mb-1">System Health</p>
            <div className="flex items-center gap-2">
              <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
              <span className="text-sm font-medium text-slate-600">All systems operational</span>
            </div>
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 overflow-auto">
        <header className="h-16 bg-white border-b border-slate-200 flex items-center justify-between px-8 sticky top-0 z-10">
          <div className="relative w-96">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" size={18} />
            <input 
              type="text" 
              placeholder="Search tickets, IDs, or users..." 
              className="w-full pl-10 pr-4 py-2 bg-slate-100 border-none rounded-lg text-sm focus:ring-2 focus:ring-indigo-500 focus:bg-white transition-all outline-none"
            />
          </div>
          
          <div className="flex items-center gap-4">
            <button className="p-2 text-slate-500 hover:bg-slate-100 rounded-lg transition-colors">
              <Bell size={20} />
            </button>
            <div className="w-8 h-8 rounded-full bg-indigo-100 border border-indigo-200 flex items-center justify-center text-indigo-700 font-bold text-xs">
              AD
            </div>
          </div>
        </header>

        <div className="p-8 max-w-7xl mx-auto space-y-8">
          {activeTab === 'overview' && (
            <>
              <div>
                <h2 className="text-2xl font-bold text-slate-900">IT Support Dashboard</h2>
                <p className="text-slate-500">Monitor and manage real-time AI-extracted tickets from all channels.</p>
              </div>

              {/* Stats Grid */}
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                <StatCard label="Total Tickets" value={stats.total} icon={<Ticket className="text-indigo-600" />} />
                <StatCard label="Pending Issues" value={stats.open} icon={<Clock className="text-amber-500" />} />
                <StatCard label="High Priority" value={stats.high_priority} icon={<AlertTriangle className="text-rose-500" />} />
                <StatCard label="Resolved" value={stats.resolved} icon={<CheckCircle2 className="text-emerald-500" />} />
              </div>

              <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                {/* Tickets Table */}
                <div className="lg:col-span-2 space-y-4">
                  <div className="flex items-center justify-between">
                    <h3 className="text-lg font-semibold flex items-center gap-2">
                      Live Ticket Stream
                      <span className="flex h-2 w-2 rounded-full bg-green-500"></span>
                    </h3>
                    <button onClick={() => setActiveTab('tickets')} className="text-sm font-medium text-indigo-600 hover:text-indigo-700">View All</button>
                  </div>
                  <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
                    <table className="w-full text-left border-collapse">
                      <thead>
                        <tr className="bg-slate-50 border-b border-slate-200">
                          <th className="px-6 py-4 text-xs font-semibold text-slate-500 uppercase tracking-wider">Ticket / Source</th>
                          <th className="px-6 py-4 text-xs font-semibold text-slate-500 uppercase tracking-wider">Issue Summary</th>
                          <th className="px-6 py-4 text-xs font-semibold text-slate-500 uppercase tracking-wider">Priority</th>
                          <th className="px-6 py-4 text-xs font-semibold text-slate-500 uppercase tracking-wider">Sentiment</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-100">
                        {tickets.slice(0, 5).length > 0 ? tickets.slice(0, 5).map((ticket) => (
                          <tr key={ticket.id} className="hover:bg-slate-50/50 transition-colors group">
                            <td className="px-6 py-4">
                              <div className="flex items-center gap-3">
                                <div className={cn(
                                  "w-8 h-8 rounded-lg flex items-center justify-center",
                                  ticket.source === 'WhatsApp' ? "bg-emerald-50 text-emerald-600" : "bg-blue-50 text-blue-600"
                                )}>
                                  {ticket.source === 'WhatsApp' ? <MessageSquare size={16} /> : <Mail size={16} />}
                                </div>
                                <div>
                                  <p className="text-sm font-bold text-slate-900">#{ticket.id}</p>
                                  <p className="text-xs text-slate-500">{ticket.source}</p>
                                </div>
                              </div>
                            </td>
                            <td className="px-6 py-4">
                              <p className="text-sm font-medium text-slate-700 truncate max-w-[200px]">{ticket.description || ticket.raw_content}</p>
                              <p className="text-xs text-slate-400">{new Date(ticket.created_at).toLocaleTimeString()}</p>
                            </td>
                            <td className="px-6 py-4">
                              <span className={cn(
                                "badge",
                                ticket.priority === 'High' ? "bg-rose-100 text-rose-700" :
                                ticket.priority === 'Medium' ? "bg-amber-100 text-amber-700" :
                                "bg-slate-100 text-slate-700"
                              )}>
                                {ticket.priority}
                              </span>
                            </td>
                            <td className="px-6 py-4">
                              <SentimentBadge sentiment={ticket.sentiment} />
                            </td>
                          </tr>
                        )) : (
                          <tr>
                            <td colSpan="4" className="px-6 py-12 text-center text-slate-400 italic">No tickets found. Send a message to get started!</td>
                          </tr>
                        )}
                      </tbody>
                    </table>
                  </div>
                </div>

                {/* Activity Logs */}
                <div className="space-y-4">
                  <h3 className="text-lg font-semibold flex items-center gap-2">
                    Recent Logs
                  </h3>
                  <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6 h-[500px] overflow-auto">
                    <div className="space-y-6">
                      {logs.slice(0, 10).map((log) => (
                        <div key={log.id} className="relative pl-6 border-l-2 border-slate-100 last:border-0 pb-6 last:pb-0">
                          <div className={cn(
                            "absolute -left-[9px] top-0 w-4 h-4 rounded-full border-2 border-white",
                            log.status === 'Success' ? "bg-green-500" : "bg-red-500"
                          )} />
                          <div className="space-y-1">
                            <div className="flex items-center justify-between">
                              <p className="text-sm font-bold text-slate-900">{log.event_type}</p>
                              <span className="text-[10px] text-slate-400 font-medium uppercase tracking-tighter">
                                {new Date(log.timestamp).toLocaleTimeString()}
                              </span>
                            </div>
                            <p className="text-xs text-slate-500 leading-relaxed">{log.message}</p>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              </div>
            </>
          )}

          {activeTab === 'tickets' && (
            <div className="space-y-6">
              <div>
                <h2 className="text-2xl font-bold text-slate-900">All Support Tickets</h2>
                <p className="text-slate-500">Detailed list of all managed IT support requests.</p>
              </div>
              <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
                <table className="w-full text-left border-collapse">
                  <thead>
                    <tr className="bg-slate-50 border-b border-slate-200">
                      <th className="px-6 py-4 text-xs font-semibold text-slate-500 uppercase tracking-wider">ID</th>
                      <th className="px-6 py-4 text-xs font-semibold text-slate-500 uppercase tracking-wider">Source</th>
                      <th className="px-6 py-4 text-xs font-semibold text-slate-500 uppercase tracking-wider">Description</th>
                      <th className="px-6 py-4 text-xs font-semibold text-slate-500 uppercase tracking-wider">Sender</th>
                      <th className="px-6 py-4 text-xs font-semibold text-slate-500 uppercase tracking-wider">Priority</th>
                      <th className="px-6 py-4 text-xs font-semibold text-slate-500 uppercase tracking-wider">Status</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {tickets.map((ticket) => (
                      <tr key={ticket.id} className="hover:bg-slate-50 transition-colors">
                        <td className="px-6 py-4 text-sm font-bold">#{ticket.id}</td>
                        <td className="px-6 py-4 text-sm font-medium">{ticket.source}</td>
                        <td className="px-6 py-4 text-sm text-slate-600">{ticket.description || ticket.raw_content}</td>
                        <td className="px-6 py-4 text-sm text-slate-500">{ticket.sender}</td>
                        <td className="px-6 py-4">
                          <span className={cn(
                            "badge",
                            ticket.priority === 'High' ? "bg-rose-100 text-rose-700" : "bg-slate-100 text-slate-700"
                          )}>
                            {ticket.priority}
                          </span>
                        </td>
                        <td className="px-6 py-4">
                          <span className="badge bg-green-100 text-green-700">{ticket.status}</span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {activeTab === 'logs' && (
            <div className="space-y-6">
              <div>
                <h2 className="text-2xl font-bold text-slate-900">System Activity Logs</h2>
                <p className="text-slate-500">Real-time tracking of ingestion, AI processing, and guardrail validation.</p>
              </div>
              <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-6 overflow-hidden">
                <div className="space-y-4">
                  {logs.map((log) => (
                    <div key={log.id} className="flex gap-4 p-4 rounded-lg bg-slate-50 border border-slate-100">
                      <div className={cn(
                        "w-2 h-10 rounded-full",
                        log.status === 'Success' ? "bg-green-500" : "bg-red-500"
                      )} />
                      <div className="flex-1">
                        <div className="flex justify-between items-start">
                          <h4 className="font-bold text-slate-900">{log.event_type}</h4>
                          <span className="text-xs text-slate-400">{new Date(log.timestamp).toLocaleString()}</span>
                        </div>
                        <p className="text-sm text-slate-600 mt-1">{log.message}</p>
                        {log.details && (
                          <pre className="mt-2 p-2 bg-slate-900 text-emerald-400 text-[10px] rounded overflow-x-auto">
                            {log.details}
                          </pre>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}

          {activeTab === 'settings' && (
            <div className="space-y-6">
              <div>
                <h2 className="text-2xl font-bold text-slate-900">Platform Settings</h2>
                <p className="text-slate-500">Configure AI models, webhook secrets, and notification preferences.</p>
              </div>
              <div className="bg-white rounded-xl border border-slate-200 shadow-sm p-8 max-w-2xl">
                <div className="space-y-6">
                  <div className="grid gap-2">
                    <label className="text-sm font-semibold">AI Model Selection</label>
                    <select className="w-full p-2 rounded-lg border border-slate-200 bg-slate-50 outline-none focus:ring-2 focus:ring-indigo-500">
                      <option>Gemini 1.5 Flash (Default)</option>
                      <option>Gemini 1.5 Pro</option>
                    </select>
                  </div>
                  <div className="grid gap-2">
                    <label className="text-sm font-semibold">WhatsApp Sandbox Secret</label>
                    <input type="password" value="••••••••••••••••" readOnly className="w-full p-2 rounded-lg border border-slate-200 bg-slate-50 outline-none" />
                  </div>
                  <button className="px-6 py-2 bg-indigo-600 text-white rounded-lg font-semibold hover:bg-indigo-700 transition-colors">
                    Save Changes
                  </button>
                </div>
              </div>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}

function NavItem({ icon, label, active = false, onClick }) {
  return (
    <button 
      onClick={onClick}
      className={cn(
        "w-full flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-colors outline-none",
        active 
          ? "bg-indigo-50 text-indigo-700" 
          : "text-slate-600 hover:bg-slate-50 hover:text-slate-900"
      )}
    >
      {icon}
      {label}
    </button>
  );
}

function StatCard({ label, value, icon }) {
  return (
    <div className="bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
      <div className="flex items-center justify-between mb-2">
        <span className="text-sm font-medium text-slate-500">{label}</span>
        <div className="w-8 h-8 rounded-lg bg-slate-50 flex items-center justify-center">
          {icon}
        </div>
      </div>
      <p className="text-2xl font-bold text-slate-900">{value}</p>
    </div>
  );
}

function SentimentBadge({ sentiment }) {
  const colors = {
    'Positive': 'bg-emerald-100 text-emerald-700',
    'Neutral': 'bg-slate-100 text-slate-700',
    'Negative': 'bg-rose-100 text-rose-700'
  };
  
  return (
    <span className={cn("badge", colors[sentiment] || colors['Neutral'])}>
      {sentiment}
    </span>
  );
}

export default App;
