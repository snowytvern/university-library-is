import { useState, useEffect, useContext } from 'react';
import { BrowserRouter, Routes, Route, Link } from 'react-router-dom';
import axios from 'axios';
import { AuthProvider, AuthContext } from './context/AuthContext';
import Login from './pages/Login';
import LibrarianPanel from './pages/LibrarianPanel';
import AdminPanel from './pages/AdminPanel';
import './index.css';

const api = axios.create({ baseURL: 'http://127.0.0.1:8000/api' });

function Catalog() {
  const [books, setBooks] = useState([]);
  const [search, setSearch] = useState('');
  const { user } = useContext(AuthContext);

  const fetchBooks = () => {
    api.get('/books/')
      .then(res => setBooks(res.data))
      .catch(err => console.error(err));
  };

  useEffect(() => {
    fetchBooks();
  }, []);

  const handleReserve = async (copyId) => {
    if (!user) {
      alert('Для бронирования нужно войти в систему!');
      return;
    }
    try {
      await axios.post('http://127.0.0.1:8000/api/reservations/', { copy: copyId });
      alert('Книга успешно забронирована!');
      fetchBooks();
    } catch (err) {
      alert('Ошибка бронирования: ' + (err.response?.data?.copy || 'Попробуйте позже'));
    }
  };

  const filteredBooks = books.filter(b =>
    b.title.toLowerCase().includes(search.toLowerCase()) ||
    b.authors.some(a => a.last_name.toLowerCase().includes(search.toLowerCase()))
  );

  return (
    <main className="container">
      <h1>Каталог книг</h1>
      <input
        type="text"
        placeholder="Поиск по названию или автору..."
        value={search}
        onChange={(e) => setSearch(e.target.value)}
      />

      <div style={{ marginTop: '20px' }}>
        {filteredBooks.map(book => (
          <div key={book.id} className="card">
            <h3>{book.title} ({book.year})</h3>
            <p><strong>Автор:</strong> {book.authors.map(a => `${a.first_name} ${a.last_name}`).join(', ') || 'Не указан'}</p>
            <p><strong>Жанр:</strong> {book.genre_name || 'Не указан'}</p>
            <p>{book.annotation}</p>

            <div style={{ marginTop: '15px' }}>
              <strong>Экземпляры в фонде:</strong> {book.copies.length}
              (Доступно: {book.available_count})

              <div style={{ marginTop: '10px', display: 'flex', gap: '10px', flexWrap: 'wrap' }}>
                {book.copies.map(copy => (
                  <div key={copy.id} style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                    <span className={`badge ${copy.status}`}>
                      {copy.inventory_number} — {copy.status === 'available' ? 'Доступен' : 'Занят'}
                    </span>
                    {copy.status === 'available' && (
                      <button onClick={() => handleReserve(copy.id)} style={{ padding: '4px 8px', fontSize: '12px' }}>
                        Забронировать
                      </button>
                    )}
                  </div>
                ))}
              </div>
            </div>
          </div>
        ))}
      </div>
    </main>
  );
}

function Navbar() {
  const { user, logout } = useContext(AuthContext);
  return (
    <header className="navbar">
      <div style={{ display: 'flex', alignItems: 'center', gap: '20px' }}>
        <h2>Библиотека ВУЗа</h2>
        <Link to="/">Каталог</Link>

        {(user?.role === 'librarian' || user?.role === 'admin') && (
          <Link to="/librarian" style={{ color: '#f1c40f', fontWeight: 'bold' }}>Панель библиотекаря</Link>
        )}

        {user?.role === 'admin' && (
          <Link to="/admin" style={{ color: '#e74c3c', fontWeight: 'bold' }}>Панель админа</Link>
        )}
      </div>

      <div>
        {user ? (
          <>
            <span>Привет, {user.username} ({user.role})</span>
            <a href="#" onClick={(e) => { e.preventDefault(); logout(); }}>Выйти</a>
          </>
        ) : (
          <Link to="/login">Войти</Link>
        )}
      </div>
    </header>
  );
}

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Navbar />
        <Routes>
          <Route path="/" element={<Catalog />} />
          <Route path="/login" element={<Login />} />
          <Route path="/librarian" element={<LibrarianPanel />} />
          <Route path="/admin" element={<AdminPanel />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;