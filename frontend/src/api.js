// LocalStorage Native Database for React Prototype
// This completely mocks an Axios/FastAPI backend using persistent HTML5 LocalStorage

const delay = (ms) => new Promise(resolve => setTimeout(resolve, ms));

const getDB = (key) => JSON.parse(localStorage.getItem(key) || '[]');
const setDB = (key, data) => localStorage.setItem(key, JSON.stringify(data));

// Initialize default admin if not exists
const initDB = () => {
  const users = getDB('ti_users');
  if (users.length === 0) {
    users.push({ id: 1, full_name: 'Admin User', email: 'admin@demo.com', password: 'password123', role: 'admin' });
    setDB('ti_users', users);
  }
};
initDB();

const api = {
  get: async (url) => {
    await delay(300);
    const currentUser = JSON.parse(localStorage.getItem('user') || '{}');
    
    if (url.includes('/admin/stats')) {
      const users = getDB('ti_users');
      const reports = getDB('ti_reports');
      return { 
        data: { 
          total_users: users.length, 
          total_reports: reports.length,
          critical_reports: reports.filter(r => r.severity === 'Critical').length
        } 
      };
    }
    
    if (url.includes('/admin/users')) {
      const users = getDB('ti_users');
      return { data: { items: users, total: users.length } };
    }

    if (url.includes('/admin/reports')) {
      let reports = getDB('ti_reports');
      // Role Based Access: Users only see their own reports
      if (currentUser.role !== 'admin') {
        reports = reports.filter(r => r.user_id === currentUser.id);
      }
      return { data: { items: [...reports].reverse(), total: reports.length } };
    }
    
    if (url.includes('/admin/sources')) {
      return { data: { items: [], total: 0 } }; // Sources not persisted in this demo
    }
    
    throw new Error('Endpoint not found');
  },
  
  post: async (url, data) => {
    await delay(400);
    
    // 1. REGISTER
    if (url.includes('/auth/register')) {
      const users = getDB('ti_users');
      if (users.find(u => u.email === data.email)) throw { response: { data: { detail: 'Email already exists' } } };
      
      const newUser = {
        id: Date.now(),
        full_name: data.full_name,
        email: data.email,
        password: data.password, // Stored in plain text for local demo only
        role: data.email.includes('admin') ? 'admin' : 'user'
      };
      users.push(newUser);
      setDB('ti_users', users);
      return { data: newUser };
    }
    
    // 2. LOGIN
    if (url.includes('/auth/login')) {
      const email = data.get('username');
      const password = data.get('password');
      const users = getDB('ti_users');
      const user = users.find(u => u.email === email && u.password === password);
      
      if (!user) throw { response: { data: { detail: 'Invalid credentials' } } };
      
      // Fake JWT token
      const token = `fake-jwt-${user.id}-${Date.now()}`;
      return { 
        data: { 
          access_token: token, 
          user: { id: user.id, email: user.email, role: user.role, full_name: user.full_name } 
        } 
      };
    }
    
    // 3. CREATE THREAT REPORT
    if (url.includes('/admin/reports')) {
      const currentUser = JSON.parse(localStorage.getItem('user') || '{}');
      const reports = getDB('ti_reports');
      const newReport = {
        id: Date.now(),
        ...data,
        user_id: currentUser.id,
        author: currentUser.email
      };
      reports.push(newReport);
      setDB('ti_reports', reports);
      return { data: newReport };
    }
    
    throw new Error('Endpoint not found');
  },
  
  put: async (url, data) => {
    await delay(400);
    if (url.includes('/admin/reports')) {
      const reports = getDB('ti_reports');
      const id = parseInt(url.split('/').pop(), 10);
      const idx = reports.findIndex(r => r.id === id);
      if (idx !== -1) {
        reports[idx] = { ...reports[idx], ...data };
        setDB('ti_reports', reports);
        return { data: reports[idx] };
      }
    }
    throw new Error('Not found');
  },
  
  delete: async (url) => {
    await delay(400);
    if (url.includes('/admin/reports')) {
      let reports = getDB('ti_reports');
      const id = parseInt(url.split('/').pop(), 10);
      reports = reports.filter(r => r.id !== id);
      setDB('ti_reports', reports);
      return { data: { msg: 'Deleted' } };
    }
    return { data: { msg: 'Success' } };
  }
};

export default api;
