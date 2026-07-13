import { useState } from 'react';
import { Link, useNavigate, NavLink, useLocation } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import AccountCircleIcon from '@mui/icons-material/AccountCircle';
import PersonIcon from '@mui/icons-material/Person';
import LogoutIcon from '@mui/icons-material/Logout';
import CalendarMonthIcon from '@mui/icons-material/CalendarMonth';
import AssignmentIcon from '@mui/icons-material/Assignment';
import UploadFileIcon from '@mui/icons-material/UploadFile';
import PeopleAltIcon from '@mui/icons-material/PeopleAlt';
import SchoolIcon from '@mui/icons-material/School';
import GroupsIcon from '@mui/icons-material/Groups';
import MeetingRoomIcon from '@mui/icons-material/MeetingRoom';
import DirectionsCarIcon from '@mui/icons-material/DirectionsCar';
import ExpandMoreIcon from '@mui/icons-material/ExpandMore';
import CategoryIcon from '@mui/icons-material/Category';
import TuneIcon from '@mui/icons-material/Tune';
import LinkIcon from '@mui/icons-material/Link';
import ManageAccountsIcon from '@mui/icons-material/ManageAccounts';
import AssignmentTurnedInIcon from '@mui/icons-material/AssignmentTurnedIn';
import Menu from '@mui/material/Menu';
import MenuItem from '@mui/material/MenuItem';
import ListItemIcon from '@mui/material/ListItemIcon';
import IconButton from '@mui/material/IconButton';
import Divider from '@mui/material/Divider';

const NAV_LINKS = {
  student: [],
  instructor: [],
  admin: [],
};

export default function Header() {
  const { user, entityId, logout } = useAuth();
  const navigate = useNavigate();

  const scheduleLink =
    user?.role === 'admin'
      ? '/admin/schedule'
      : user && entityId && (user.role === 'student' || user.role === 'instructor')
      ? `/schedule/${user.role}/${entityId}`
      : null;
  const location = useLocation();
  const [anchorEl, setAnchorEl] = useState(null);
  const [testingAnchor, setTestingAnchor] = useState(null);
  const [catalogAnchor, setCatalogAnchor] = useState(null);
  const [manageAnchor, setManageAnchor] = useState(null);

  const handleOpenCatalogMenu = (e) => setCatalogAnchor(e.currentTarget);
  const handleCloseCatalogMenu = () => setCatalogAnchor(null);

  const handleOpenManageMenu = (e) => setManageAnchor(e.currentTarget);
  const handleCloseManageMenu = () => setManageAnchor(null);

  const isCatalogActive = ['/admin/categories', '/admin/transmissions', '/admin/category-transmissions']
    .some((p) => location.pathname.startsWith(p));

  const isManageActive = ['/admin/students', '/admin/groups', '/admin/instructors', '/admin/cabinets', '/admin/vehicles']
    .some((p) => location.pathname.startsWith(p));

  const handleOpenMenu = (e) => setAnchorEl(e.currentTarget);
  const handleCloseMenu = () => setAnchorEl(null);

  const handleOpenTestingMenu = (e) => setTestingAnchor(e.currentTarget);
  const handleCloseTestingMenu = () => setTestingAnchor(null);

  const handleLogout = () => {
    handleCloseMenu();
    logout();
    navigate('/login');
  };

  const handleProfile = () => {
    handleCloseMenu();
    navigate('/profile');
  };

  const ROLE_LABELS = { admin: 'Адміністратор', instructor: 'Інструктор', student: 'Студент' };

  const navLinks = user ? (NAV_LINKS[user.role] || []) : [];

  return (
    <header className="sticky top-0 z-[100] bg-blue-800 text-white shadow-md">
      <div className="max-w-6xl mx-auto px-6 h-16 flex items-center gap-8">
        <Link
          to="/"
          className="text-lg font-bold text-white no-underline tracking-wide shrink-0 hover:text-blue-200 transition-colors"
        >
          Автошкола
        </Link>

        <nav className="flex items-center gap-1 flex-1">
          {navLinks.map(({ to, label }) => (
            <NavLink
              key={to}
              to={to}
              className={({ isActive }) =>
                'inline-flex items-center px-3.5 py-1.5 rounded-md text-sm font-medium transition-colors ' +
                (isActive
                  ? 'bg-white/20 text-white'
                  : 'text-blue-200 hover:bg-white/12 hover:text-white')
              }
            >
              {label}
            </NavLink>
          ))}
          {scheduleLink && (
            <NavLink
              to={scheduleLink}
              className={({ isActive }) =>
                'inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-md text-sm font-medium transition-colors ' +
                (isActive
                  ? 'bg-white/20 text-white'
                  : 'text-blue-200 hover:bg-white/12 hover:text-white')
              }
            >
              <CalendarMonthIcon sx={{ fontSize: 16 }} />
              {user?.role === 'admin' ? 'Розклад' : 'Мій розклад'}
            </NavLink>
          )}

          {(user?.role === 'student' || user?.role === 'admin') && (
            <NavLink
              to={user?.role === 'admin' ? '/admin/requests' : '/requests'}
              className={({ isActive }) =>
                'inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-md text-sm font-medium transition-colors ' +
                (isActive
                  ? 'bg-white/20 text-white'
                  : 'text-blue-200 hover:bg-white/12 hover:text-white')
              }
            >
              <AssignmentTurnedInIcon sx={{ fontSize: 16 }} />
              Заявки
            </NavLink>
          )}

          {(user?.role === 'student' || user?.role === 'instructor') && (
            <NavLink
              to="/testing"
              className={({ isActive }) =>
                'inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-md text-sm font-medium transition-colors ' +
                (isActive
                  ? 'bg-white/20 text-white'
                  : 'text-blue-200 hover:bg-white/12 hover:text-white')
              }
            >
              <AssignmentIcon sx={{ fontSize: 16 }} />
              Тести
            </NavLink>
          )}

          {user?.role === 'admin' && (
            <>
              <button
                onClick={handleOpenManageMenu}
                className={
                  'inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-md text-sm font-medium transition-colors ' +
                  (isManageActive || manageAnchor
                    ? 'bg-white/20 text-white'
                    : 'text-blue-200 hover:bg-white/12 hover:text-white')
                }
              >
                <ManageAccountsIcon sx={{ fontSize: 16 }} />
                Керування
                <ExpandMoreIcon sx={{ fontSize: 16 }} />
              </button>
              <Menu
                anchorEl={manageAnchor}
                open={Boolean(manageAnchor)}
                onClose={handleCloseManageMenu}
                slotProps={{
                  paper: {
                    elevation: 4,
                    sx: { borderRadius: 2, mt: 0.5, minWidth: 200 },
                  },
                }}
                transformOrigin={{ horizontal: 'left', vertical: 'top' }}
                anchorOrigin={{ horizontal: 'left', vertical: 'bottom' }}
              >
                <MenuItem
                  onClick={() => { handleCloseManageMenu(); navigate('/admin/students'); }}
                  sx={{ py: 1.25, px: 2, fontSize: '0.875rem', gap: 1.5 }}
                >
                  <ListItemIcon sx={{ minWidth: 'unset' }}>
                    <SchoolIcon fontSize="small" sx={{ color: 'text.secondary' }} />
                  </ListItemIcon>
                  Студенти
                </MenuItem>
                <MenuItem
                  onClick={() => { handleCloseManageMenu(); navigate('/admin/groups'); }}
                  sx={{ py: 1.25, px: 2, fontSize: '0.875rem', gap: 1.5 }}
                >
                  <ListItemIcon sx={{ minWidth: 'unset' }}>
                    <GroupsIcon fontSize="small" sx={{ color: 'text.secondary' }} />
                  </ListItemIcon>
                  Групи
                </MenuItem>
                <MenuItem
                  onClick={() => { handleCloseManageMenu(); navigate('/admin/instructors'); }}
                  sx={{ py: 1.25, px: 2, fontSize: '0.875rem', gap: 1.5 }}
                >
                  <ListItemIcon sx={{ minWidth: 'unset' }}>
                    <PeopleAltIcon fontSize="small" sx={{ color: 'text.secondary' }} />
                  </ListItemIcon>
                  Інструктори
                </MenuItem>
                <MenuItem
                  onClick={() => { handleCloseManageMenu(); navigate('/admin/cabinets'); }}
                  sx={{ py: 1.25, px: 2, fontSize: '0.875rem', gap: 1.5 }}
                >
                  <ListItemIcon sx={{ minWidth: 'unset' }}>
                    <MeetingRoomIcon fontSize="small" sx={{ color: 'text.secondary' }} />
                  </ListItemIcon>
                  Кабінети
                </MenuItem>
                <MenuItem
                  onClick={() => { handleCloseManageMenu(); navigate('/admin/vehicles'); }}
                  sx={{ py: 1.25, px: 2, fontSize: '0.875rem', gap: 1.5 }}
                >
                  <ListItemIcon sx={{ minWidth: 'unset' }}>
                    <DirectionsCarIcon fontSize="small" sx={{ color: 'text.secondary' }} />
                  </ListItemIcon>
                  Транспорт
                </MenuItem>
              </Menu>
            </>
          )}

          {user?.role === 'admin' && (
            <>
              <button
                onClick={handleOpenCatalogMenu}
                className={
                  'inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-md text-sm font-medium transition-colors ' +
                  (isCatalogActive || catalogAnchor
                    ? 'bg-white/20 text-white'
                    : 'text-blue-200 hover:bg-white/12 hover:text-white')
                }
              >
                <CategoryIcon sx={{ fontSize: 16 }} />
                Кваліфікації
                <ExpandMoreIcon sx={{ fontSize: 16 }} />
              </button>
              <Menu
                anchorEl={catalogAnchor}
                open={Boolean(catalogAnchor)}
                onClose={handleCloseCatalogMenu}
                slotProps={{
                  paper: {
                    elevation: 4,
                    sx: { borderRadius: 2, mt: 0.5, minWidth: 210 },
                  },
                }}
                transformOrigin={{ horizontal: 'left', vertical: 'top' }}
                anchorOrigin={{ horizontal: 'left', vertical: 'bottom' }}
              >
                <MenuItem
                  onClick={() => { handleCloseCatalogMenu(); navigate('/admin/categories'); }}
                  sx={{ py: 1.25, px: 2, fontSize: '0.875rem', gap: 1.5 }}
                >
                  <ListItemIcon sx={{ minWidth: 'unset' }}>
                    <CategoryIcon fontSize="small" sx={{ color: 'text.secondary' }} />
                  </ListItemIcon>
                  Категорії
                </MenuItem>
                <MenuItem
                  onClick={() => { handleCloseCatalogMenu(); navigate('/admin/transmissions'); }}
                  sx={{ py: 1.25, px: 2, fontSize: '0.875rem', gap: 1.5 }}
                >
                  <ListItemIcon sx={{ minWidth: 'unset' }}>
                    <TuneIcon fontSize="small" sx={{ color: 'text.secondary' }} />
                  </ListItemIcon>
                  Трансмісії
                </MenuItem>
                <MenuItem
                  onClick={() => { handleCloseCatalogMenu(); navigate('/admin/category-transmissions'); }}
                  sx={{ py: 1.25, px: 2, fontSize: '0.875rem', gap: 1.5 }}
                >
                  <ListItemIcon sx={{ minWidth: 'unset' }}>
                    <LinkIcon fontSize="small" sx={{ color: 'text.secondary' }} />
                  </ListItemIcon>
                  Категорія + Трансмісія
                </MenuItem>
              </Menu>
            </>
          )}

          {user?.role === 'admin' && (
            <>
              <button
                onClick={handleOpenTestingMenu}
                className={
                  'inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-md text-sm font-medium transition-colors ' +
                  (testingAnchor
                    ? 'bg-white/20 text-white'
                    : 'text-blue-200 hover:bg-white/12 hover:text-white')
                }
              >
                <AssignmentIcon sx={{ fontSize: 16 }} />
                Тестування
                <ExpandMoreIcon sx={{ fontSize: 16 }} />
              </button>
              <Menu
                anchorEl={testingAnchor}
                open={Boolean(testingAnchor)}
                onClose={handleCloseTestingMenu}
                slotProps={{
                  paper: {
                    elevation: 4,
                    sx: { borderRadius: 2, mt: 0.5, minWidth: 180 },
                  },
                }}
                transformOrigin={{ horizontal: 'left', vertical: 'top' }}
                anchorOrigin={{ horizontal: 'left', vertical: 'bottom' }}
              >
                <MenuItem
                  onClick={() => { handleCloseTestingMenu(); navigate('/testing'); }}
                  sx={{ py: 1.25, px: 2, fontSize: '0.875rem', gap: 1.5 }}
                >
                  <ListItemIcon sx={{ minWidth: 'unset' }}>
                    <AssignmentIcon fontSize="small" sx={{ color: 'text.secondary' }} />
                  </ListItemIcon>
                  Тести
                </MenuItem>
                <MenuItem
                  onClick={() => { handleCloseTestingMenu(); navigate('/admin/testing/upload'); }}
                  sx={{ py: 1.25, px: 2, fontSize: '0.875rem', gap: 1.5 }}
                >
                  <ListItemIcon sx={{ minWidth: 'unset' }}>
                    <UploadFileIcon fontSize="small" sx={{ color: 'text.secondary' }} />
                  </ListItemIcon>
                  Завантажити тести
                </MenuItem>
              </Menu>
            </>
          )}
        </nav>

        {user ? (
          <div>
            <IconButton onClick={handleOpenMenu} size="large" sx={{ color: 'inherit' }}>
              <AccountCircleIcon fontSize="large" />
            </IconButton>
            <Menu
              anchorEl={anchorEl}
              open={Boolean(anchorEl)}
              onClose={handleCloseMenu}
              slotProps={{
                paper: {
                  elevation: 4,
                  sx: {
                    minWidth: 220,
                    borderRadius: 2.5,
                    mt: 0.75,
                    overflow: 'visible',
                    '&::before': {
                      content: '""',
                      display: 'block',
                      position: 'absolute',
                      top: 0,
                      right: 18,
                      width: 10,
                      height: 10,
                      bgcolor: 'background.paper',
                      transform: 'translateY(-50%) rotate(45deg)',
                      boxShadow: '-1px -1px 2px rgba(0,0,0,0.06)',
                      zIndex: 0,
                    },
                  },
                },
              }}
              transformOrigin={{ horizontal: 'right', vertical: 'top' }}
              anchorOrigin={{ horizontal: 'right', vertical: 'bottom' }}
            >
              <div className="px-4 py-3">
                <p className="text-[11px] font-semibold uppercase tracking-widest text-slate-400 mb-1">
                  Авторизовано як
                </p>
                <p className="text-sm font-bold text-slate-800 capitalize">{ROLE_LABELS[user.role] || user.role}</p>
                {user.email && (
                  <p className="text-xs text-slate-500 mt-0.5 truncate">{user.email}</p>
                )}
              </div>

              <Divider />

              <MenuItem
                onClick={handleProfile}
                sx={{ py: 1.5, px: 2.5, fontSize: '0.875rem', gap: 1.5, fontWeight: 500 }}
              >
                <PersonIcon fontSize="small" sx={{ color: 'text.secondary' }} />
                Профіль
              </MenuItem>
              <MenuItem
                onClick={handleLogout}
                sx={{ py: 1.5, px: 2.5, fontSize: '0.875rem', gap: 1.5, fontWeight: 500, color: 'error.main' }}
              >
                <LogoutIcon fontSize="small" />
                Вийти
              </MenuItem>
            </Menu>
          </div>
        ) : (
          <div className="flex items-center gap-2">
            <Link
              to="/login"
              className="inline-flex items-center justify-center px-4 py-1.5 bg-white text-blue-800 rounded-lg text-sm font-semibold transition hover:bg-blue-50 active:scale-[0.98]"
            >
              Увійти
            </Link>
          </div>
        )}
      </div>
    </header>
  );
}
