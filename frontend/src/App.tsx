import { useState, useEffect } from 'react';
import Login from './components/Login';
import Chatbot from './components/Chatbot';
import './styles/App.css';

export default function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);

  useEffect(() => {
    const token = localStorage.getItem('access_token');
    setIsAuthenticated(!!token);
  }, []);

  return isAuthenticated ? (
    <Chatbot />
  ) : (
    <Login onLogin={() => setIsAuthenticated(true)} />
  );
}
