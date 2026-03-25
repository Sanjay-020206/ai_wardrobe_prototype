import React, {useState, useEffect} from 'react';
import axios from 'axios';
import Wardrobe from './pages/Wardrobe';
import Recommend from './pages/Recommend';
export default function App(){
  const [page,setPage]=useState('wardrobe');
  return (
    <div className="app">
      <header className="topbar">
        <h1>AI Wardrobe Advisor</h1>
        <nav>
          <button onClick={()=>setPage('wardrobe')}>Wardrobe</button>
          <button onClick={()=>setPage('recommend')}>Recommend</button>
        </nav>
      </header>
      <main className="main">
        {page==='wardrobe' ? <Wardrobe/> : <Recommend/>}
      </main>
      <footer className="footer">Neat & tidy prototype • React + Flask</footer>
    </div>
  )
}