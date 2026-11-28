import { useState, useEffect } from 'react';
import axios from 'axios';
import './index.css';

const api = axios.create({ baseURL: 'http://127.0.0.1:8000/api' });

function App() {
  const [books, setBooks] = useState([]);
  const [search, setSearch] = useState('');

  useEffect(() => {
    api.get('/books/')
      .then(res => setBooks(res.data))
      .catch(err => console.error(err));
  }, []);

  const filteredBooks = books.filter(b =>
    b.title.toLowerCase().includes(search.toLowerCase()) ||
    b.authors.some(a => a.last_name.toLowerCase().includes(search.toLowerCase()))
  );

  return (
    <div>
      <header className="navbar">
        <h2>Библиотека ВУЗа</h2>
        <div>
          <a href="#">Вход для сотрудников</a>
        </div>
      </header>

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
                    <span key={copy.id} className={`badge ${copy.status}`}>
                      {copy.inventory_number} — {copy.status === 'available' ? 'Доступен' : 'Выдан'}
                    </span>
                  ))}
                </div>
              </div>

              {book.available_count > 0 && (
                <button style={{ marginTop: '15px' }}>Забронировать</button>
              )}
            </div>
          ))}
        </div>
      </main>
    </div>
  );
}

export default App;