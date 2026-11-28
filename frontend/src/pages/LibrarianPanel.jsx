import { useState, useEffect, useContext } from 'react';
import axios from 'axios';
import { AuthContext } from '../context/AuthContext';

export default function LibrarianPanel() {
  const { user } = useContext(AuthContext);
  const [reservations, setReservations] = useState([]);
  const [loans, setLoans] = useState([]);

  const fetchData = () => {
    axios.get('http://127.0.0.1:8000/api/reservations/').then(res => setReservations(res.data)).catch(console.error);
    axios.get('http://127.0.0.1:8000/api/loans/').then(res => setLoans(res.data)).catch(console.error);
  };

  useEffect(() => {
    if (user && (user.role === 'librarian' || user.role === 'admin')) {
      fetchData();
    }
  }, [user]);

  const handleConfirm = async (id) => {
    try {
      await axios.post(`http://127.0.0.1:8000/api/reservations/${id}/confirm/`);
      fetchData();
    } catch (err) {
      alert('Ошибка подтверждения');
    }
  };

  const handleIssue = async (reservation) => {
    try {
      await axios.post('http://127.0.0.1:8000/api/loans/issue/', {
        copy: reservation.copy,
        reader: reservation.reader,
        days: 14
      });
      fetchData();
    } catch (err) {
      console.error(err);
      alert('Ошибка при выдаче книги');
    }
  };

  const handleReturn = async (loanId) => {
    try {
      await axios.post(`http://127.0.0.1:8000/api/loans/${loanId}/return_book/`);
      fetchData();
    } catch (err) {
      alert('Ошибка при возврате');
    }
  };

  if (!user || (user.role !== 'librarian' && user.role !== 'admin')) {
    return <div className="container"><h2>Доступ запрещен. Вы не библиотекарь.</h2></div>;
  }

  return (
    <div className="container">
      <h2>Панель библиотекаря</h2>

      <h3>Новые бронирования (Ожидают)</h3>
      {reservations.filter(r => r.status === 'pending').length === 0 ? <p>Нет новых броней</p> : (
        reservations.filter(r => r.status === 'pending').map(r => (
          <div key={r.id} className="card">
            <p><strong>Книга:</strong> {r.book_title} [{r.copy_inventory}]</p>
            <p><strong>Читатель:</strong> {r.reader_username}</p>
            <button onClick={() => handleConfirm(r.id)} style={{ marginRight: '10px' }}>Подтвердить бронь</button>
          </div>
        ))
      )}

      <h3 style={{ marginTop: '30px' }}>Подтвержденные брони (Готовы к выдаче)</h3>
      {reservations.filter(r => r.status === 'confirmed').length === 0 ? <p>Нет подтвержденных броней</p> : (
        reservations.filter(r => r.status === 'confirmed').map(r => (
          <div key={r.id} className="card">
            <p><strong>Книга:</strong> {r.book_title} [{r.copy_inventory}]</p>
            <p><strong>Читатель:</strong> {r.reader_username}</p>
            <button onClick={() => handleIssue(r)}>Выдать книгу на руки</button>
          </div>
        ))
      )}

      <h3 style={{ marginTop: '30px' }}>Активные выдачи (На руках)</h3>
      {loans.filter(l => l.status !== 'closed').length === 0 ? <p>Нет активных выдач</p> : (
        loans.filter(l => l.status !== 'closed').map(l => (
          <div key={l.id} className="card">
            <p><strong>Книга:</strong> {l.book_title} [{l.copy_inventory}]</p>
            <p><strong>Читатель:</strong> {l.reader_username}</p>
            <p><strong>Срок возврата:</strong> {new Date(l.due_at).toLocaleDateString()}</p>
            <button onClick={() => handleReturn(l.id)}>Принять возврат</button>
          </div>
        ))
      )}
    </div>
  );
}