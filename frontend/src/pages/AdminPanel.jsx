import { useState, useEffect, useContext } from 'react';
import axios from 'axios';
import { AuthContext } from '../context/AuthContext';

export default function AdminPanel() {
  const { user } = useContext(AuthContext);
  const [users, setUsers] = useState([]);

  // Состояния для добавления книги
  const [title, setTitle] = useState('');
  const [year, setYear] = useState('');
  const [isbn, setIsbn] = useState('');

  // Состояния для создания пользователя
  const [newUsername, setNewUsername] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [newFirstName, setNewFirstName] = useState('');
  const [newLastName, setNewLastName] = useState('');
  const [newRole, setNewRole] = useState('reader');

  const fetchUsers = () => {
    axios.get('http://127.0.0.1:8000/api/users/')
      .then(res => setUsers(res.data))
      .catch(err => console.error("Ошибка доступа:", err));
  };

  useEffect(() => {
    if (user && user.role === 'admin') {
      fetchUsers();
    }
  }, [user]);

  const handleRoleChange = async (userId, role) => {
    try {
      await axios.patch(`http://127.0.0.1:8000/api/users/${userId}/`, { role });
      fetchUsers();
      alert('Роль успешно изменена!');
    } catch (err) {
      alert('Ошибка при смене роли');
    }
  };

  const handleCreateUser = async (e) => {
    e.preventDefault();
    try {
      await axios.post('http://127.0.0.1:8000/api/users/', {
        username: newUsername,
        password: newPassword,
        first_name: newFirstName,
        last_name: newLastName,
        role: newRole
      });
      alert('Пользователь успешно создан!');
      setNewUsername(''); setNewPassword(''); setNewFirstName(''); setNewLastName('');
      fetchUsers(); // Обновляем список
    } catch (err) {
      alert('Ошибка при создании. Возможно, такой логин уже существует.');
    }
  };

  const handleAddBook = async (e) => {
    e.preventDefault();
    try {
      await axios.post('http://127.0.0.1:8000/api/books/', {
        title: title,
        year: year ? parseInt(year) : null,
        isbn: isbn
      });
      alert('Книга успешно добавлена в каталог!');
      setTitle(''); setYear(''); setIsbn('');
    } catch (err) {
      alert('Ошибка при добавлении книги');
    }
  };

  if (!user || user.role !== 'admin') {
    return <div className="container"><h2>Доступ запрещен. Вы не администратор.</h2></div>;
  }

  return (
    <div className="container">
      <h2>Панель администратора</h2>

      {/* Форма создания пользователя */}
      <div style={{ marginTop: '30px' }}>
        <h3>Создать нового пользователя</h3>
        <form onSubmit={handleCreateUser} className="card" style={{ display: 'flex', gap: '10px', flexWrap: 'wrap', alignItems: 'flex-end' }}>
          <div>
            <label>Логин:</label><br/>
            <input type="text" value={newUsername} onChange={e => setNewUsername(e.target.value)} required />
          </div>
          <div>
            <label>Пароль:</label><br/>
            <input type="password" value={newPassword} onChange={e => setNewPassword(e.target.value)} required />
          </div>
          <div>
            <label>Имя:</label><br/>
            <input type="text" value={newFirstName} onChange={e => setNewFirstName(e.target.value)} />
          </div>
          <div>
            <label>Фамилия:</label><br/>
            <input type="text" value={newLastName} onChange={e => setNewLastName(e.target.value)} />
          </div>
          <div>
            <label>Роль:</label><br/>
            <select value={newRole} onChange={e => setNewRole(e.target.value)} style={{ padding: '8px' }}>
              <option value="reader">Читатель</option>
              <option value="librarian">Библиотекарь</option>
              <option value="admin">Администратор</option>
            </select>
          </div>
          <button type="submit" style={{ height: '38px' }}>Создать</button>
        </form>
      </div>

      {/* Блок управления пользователями */}
      <div style={{ marginTop: '40px' }}>
        <h3>Список пользователей</h3>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))', gap: '15px' }}>
          {users.map(u => (
            <div key={u.id} className="card">
              <p><strong>{u.username}</strong> ({u.first_name} {u.last_name})</p>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginTop: '10px' }}>
                <label>Роль:</label>
                <select
                  value={u.role}
                  onChange={(e) => handleRoleChange(u.id, e.target.value)}
                  disabled={u.username === 'admin'}
                  style={{ padding: '5px' }}
                >
                  <option value="reader">Читатель</option>
                  <option value="librarian">Библиотекарь</option>
                  <option value="admin">Администратор</option>
                </select>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Блок добавления книги */}
      <div style={{ marginTop: '40px', marginBottom: '50px' }}>
        <h3>Добавить новую книгу</h3>
        <form onSubmit={handleAddBook} className="card" style={{ maxWidth: '400px' }}>
          <div style={{ marginBottom: '10px' }}>
            <label>Название книги:</label>
            <input type="text" value={title} onChange={e => setTitle(e.target.value)} required />
          </div>
          <div style={{ marginBottom: '10px' }}>
            <label>Год издания:</label>
            <input type="number" value={year} onChange={e => setYear(e.target.value)} />
          </div>
          <div style={{ marginBottom: '15px' }}>
            <label>ISBN:</label>
            <input type="text" value={isbn} onChange={e => setIsbn(e.target.value)} />
          </div>
          <button type="submit">Добавить в каталог</button>
        </form>
      </div>
    </div>
  );
}