import React, { useEffect, useState } from 'react';
import axios from 'axios';

export default function Wardrobe() {
  const [items, setItems] = useState([]);
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);

  const loadItems = async () => {
    const r = await axios.get('/api/wardrobe');
    setItems(r.data);
  };

  useEffect(() => {
    loadItems();
  }, []);

  const addItem = async () => {
    if (!file) return alert('Please choose an image!');
    const formData = new FormData();
    formData.append('file', file);
    setLoading(true);
    try {
      await axios.post('/api/add_item', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setFile(null);
      await loadItems();
      alert('Item added successfully!');
    } catch (e) {
      alert('Upload failed');
    }
    setLoading(false);
  };

  const removeItem = async (id) => {
    if (!window.confirm('Delete this item?')) return;
    await axios.delete(`/api/delete_item/${id}`);
    loadItems();
  };

  return (
    <div>
      <h2>Wardrobe</h2>
      <div className="controls">
        <input
          type="file"
          onChange={(e) => setFile(e.target.files[0])}
          accept="image/*"
          className="input"
        />
        <button onClick={addItem} disabled={loading} className="btn">
          {loading ? 'Uploading...' : 'Add Item'}
        </button>
      </div>
      <div className="grid">
        {items.map((it) => (
          <div className="card" key={it.id}>
            <img src={it.url} alt={it.label} />
            <div className="label">{it.label}</div>
            <div style={{ marginTop: 8, fontSize: 12, color: '#9fb2d1' }}>
              {it.category.toUpperCase()}
            </div>
            <button
              onClick={() => removeItem(it.id)}
              style={{
                marginTop: 8,
                background: '#b91c1c',
                color: 'white',
                border: 0,
                borderRadius: 8,
                padding: '4px 8px',
                cursor: 'pointer',
              }}
            >
              Delete
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
