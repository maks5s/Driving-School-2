import { createContext, useContext, useState, useCallback, useEffect } from 'react';
import { jwtDecode } from 'jwt-decode';
import { getStudentMe, getInstructorMe } from '../api/users';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [token, setToken] = useState(() => localStorage.getItem('token'));
  const [entityId, setEntityId] = useState(null);

  const user = token
    ? (() => { try { return jwtDecode(token); } catch { return null; } })()
    : null;

  useEffect(() => {
    if (!token) {
      setEntityId(null);
      return;
    }
    let decoded;
    try { decoded = jwtDecode(token); } catch { setEntityId(null); return; }

    const fetchEntityId = async () => {
      try {
        if (decoded.role === 'student') {
          const { data } = await getStudentMe();
          setEntityId(data.student_id);
        } else if (decoded.role === 'instructor') {
          const { data } = await getInstructorMe();
          setEntityId(data.instructor_id);
        } else {
          setEntityId(null);
        }
      } catch {
        setEntityId(null);
      }
    };

    fetchEntityId();
  }, [token]);

  const login = useCallback((newToken) => {
    localStorage.setItem('token', newToken);
    setToken(newToken);
  }, []);

  const logout = useCallback(() => {
    localStorage.removeItem('token');
    setToken(null);
    setEntityId(null);
  }, []);

  return (
    <AuthContext.Provider value={{ token, user, entityId, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  return useContext(AuthContext);
}
