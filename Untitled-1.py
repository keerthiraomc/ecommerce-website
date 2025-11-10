
{
  "name": "ecom-backend",
  "version": "1.0.0",
  "main": "server.js",
  "scripts": {
    "start": "node server.js",
    "dev": "nodemon server.js",
    "seed": "node seed.js"
  },
  "dependencies": {
    "cors": "^2.8.5",
    "dotenv": "^16.0.0",
    "express": "^4.18.2",
    "mongoose": "^7.0.0"
  },
  "devDependencies": {
    "nodemon": "^2.0.20"
  }
}

backend/.env (create this file)

PORT=5000
MONGO_URI=YOUR_MONGODB_URI

backend/server.js

require('dotenv').config();
const express = require('express');
const mongoose = require('mongoose');
const cors = require('cors');

const Product = require('./models/Product');

const app = express();
app.use(cors());
app.use(express.json());

const PORT = process.env.PORT || 5000;

mongoose.connect(process.env.MONGO_URI, { useNewUrlParser: true, useUnifiedTopology: true })
  .then(()=> console.log('MongoDB connected'))
  .catch(err=> console.error(err));

// Routes
app.get('/api/products', async (req, res) => {
  const products = await Product.find();
  res.json(products);
});

app.get('/api/products/:id', async (req, res) => {
  const p = await Product.findById(req.params.id);
  if (!p) return res.status(404).json({ message: 'Product not found' });
  res.json(p);
});

// simple cart/order endpoint example (no payment)
app.post('/api/orders', async (req, res) => {
  const { items, name, email } = req.body;
  // in real app: validate, save to DB, send email, etc.
  res.json({ message: 'Order received', itemsCount: items.length, name, email });
});

app.listen(PORT, ()=> console.log(Server running on ${PORT}));

backend/models/Product.js

const mongoose = require('mongoose');

const ProductSchema = new mongoose.Schema({
  title: { type: String, required: true },
  description: String,
  price: { type: Number, required: true },
  image: String,
  stock: { type: Number, default: 10 }
});

module.exports = mongoose.model('Product', ProductSchema);

backend/seed.js (run npm run seed to populate DB once)

require('dotenv').config();
const mongoose = require('mongoose');
const Product = require('./models/Product');

const products = [
  { title: 'Wireless Headphones', description: 'Comfortable, long battery life', price: 199.99, image: 'https://via.placeholder.com/200', stock: 20 },
  { title: 'Smart Watch', description: 'Heart rate & fitness tracking', price: 149.99, image: 'https://via.placeholder.com/200', stock: 15 },
  { title: 'Bluetooth Speaker', description: 'Portable speaker with rich bass', price: 79.99, image: 'https://via.placeholder.com/200', stock: 30 }
];

mongoose.connect(process.env.MONGO_URI)
  .then(async () => {
    console.log('Connected to DB, seeding...');
    await Product.deleteMany({});
    await Product.insertMany(products);
    console.log('Seeded products');
    process.exit(0);
  })
  .catch(err => {
    console.error(err);
    process.exit(1);
  });

Run backend

1. cd backend


2. npm install


3. create .env with MONGO_URI and PORT


4. npm run seed (optional, to populate products)


5. npm run dev (or npm start)




---

Frontend (React)

Folder: frontend/

Use create-react-app (or Vite). I'll show CRA structure for familiarity.

frontend/package.json (only the important parts; create app normally and replace/add files)

{
  "name": "ecom-frontend",
  "version": "1.0.0",
  "private": true,
  "proxy": "http://localhost:5000",
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.14.1",
    "react-scripts": "5.0.1"
  },
  "scripts": {
    "start": "react-scripts start",
    "build": "react-scripts build"
  }
}

frontend/src/index.js

import React from 'react';
import { createRoot } from 'react-dom/client';
import App from './App';
import { BrowserRouter } from 'react-router-dom';
import { CartProvider } from './store/CartContext';
import './index.css';

createRoot(document.getElementById('root')).render(
  <BrowserRouter>
    <CartProvider>
      <App />
    </CartProvider>
  </BrowserRouter>
);

frontend/src/App.js

import React from 'react';
import { Routes, Route, Link } from 'react-router-dom';
import ProductList from './pages/ProductList';
import ProductDetail from './pages/ProductDetail';
import CartPage from './pages/CartPage';
import { useCart } from './store/CartContext';

export default function App(){
  const { cart } = useCart();
  return (
    <div style={{ maxWidth: 1100, margin: '0 auto', padding: 20 }}>
      <header style={{ display:'flex', justifyContent:'space-between', alignItems:'center' }}>
        <h1><Link to="/">MyShop</Link></h1>
        <nav>
          <Link to="/cart">Cart ({cart.reduce((s,i)=>s + i.qty,0)})</Link>
        </nav>
      </header>

      <main style={{ marginTop: 20 }}>
        <Routes>
          <Route path="/" element={<ProductList/>} />
          <Route path="/product/:id" element={<ProductDetail/>} />
          <Route path="/cart" element={<CartPage/>} />
        </Routes>
      </main>
    </div>
  );
}

frontend/src/store/CartContext.js

import React, { createContext, useContext, useReducer } from 'react';

const CartContext = createContext();

function reducer(state, action){
  switch(action.type){
    case 'ADD':
      {
        const found = state.find(i => i._id === action.product._id);
        if(found){
          return state.map(i => i._id === action.product._id ? {...i, qty: i.qty + action.qty} : i);
        } else {
          return [...state, {...action.product, qty: action.qty}];
        }
      }
    case 'REMOVE':
      return state.filter(i => i._id !== action.id);
    case 'UPDATE_QTY':
      return state.map(i => i._id === action.id ? {...i, qty: action.qty} : i);
    case 'CLEAR':
      return [];
    default:
      return state;
  }
}

export const CartProvider = ({ children }) => {
  const [cart, dispatch] = useReducer(reducer, []);
  return <CartContext.Provider value={{ cart, dispatch }}>{children}</CartContext.Provider>;
};

export const useCart = () => useContext(CartContext);

frontend/src/pages/ProductList.js

import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';

export default function ProductList(){
  const [products, setProducts] = useState([]);
  useEffect(()=> {
    fetch('/api/products')
      .then(r=> r.json())
      .then(setProducts)
      .catch(console.error);
  }, []);
  return (
    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: 16 }}>
      {products.map(p => (
        <div key={p._id} style={{ border: '1px solid #ddd', padding: 12, borderRadius: 8 }}>
          <img src={p.image || 'https://via.placeholder.com/200'} alt={p.title} style={{ width:'100%', height:140, objectFit:'cover' }} />
          <h3>{p.title}</h3>
          <p>₹{p.price.toFixed(2)}</p>
          <Link to={/product/${p._id}}>View</Link>
        </div>
      ))}
    </div>
  );
}

frontend/src/pages/ProductDetail.js

import React, { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import { useCart } from '../store/CartContext';

export default function ProductDetail(){
  const { id } = useParams();
  const [product, setProduct] = useState(null);
  const [qty, setQty] = useState(1);
  const { dispatch } = useCart();

  useEffect(()=>{
    fetch(/api/products/${id}).then(r=>r.json()).then(setProduct).catch(console.error);
  }, [id]);

  if(!product) return <div>Loading...</div>;

  return (
    <div style={{ display: 'flex', gap: 20 }}>
      <img src={product.image || 'https://via.placeholder.com/400'} alt={product.title} style={{ width: 360, objectFit:'cover' }} />
      <div>
        <h2>{product.title}</h2>
        <p>{product.description}</p>
        <p>₹{product.price.toFixed(2)}</p>
        <div>
          <label>Qty: </label>
          <input type="number" min="1" value={qty} onChange={e=>setQty(+e.target.value)} style={{ width:60 }} />
        </div>
        <button style={{ marginTop: 12 }} onClick={()=>{
          dispatch({ type: 'ADD', product, qty });
          alert('Added to cart');
        }}>Add to cart</button>
      </div>
    </div>
  );
}

frontend/src/pages/CartPage.js

import React from 'react';
import { useCart } from '../store/CartContext';

export default function CartPage(){
  const { cart, dispatch } = useCart();

  const total = cart.reduce((s,i)=> s + i.qty * i.price, 0);

  const placeOrder = async () => {
    const res = await fetch('/api/orders', {
      method: 'POST',
      headers: {'Content-Type':'application/json'},
      body: JSON.stringify({ items: cart, name: 'Test User', email: 'test@example.com' })
    });
    const data = await res.json();
    alert(data.message);
    dispatch({ type: 'CLEAR' });
  };

  if(cart.length === 0) return <div>Your cart is empty</div>;

  return (
    <div>
      {cart.map(item => (
        <div key={item._id} style={{ display:'flex', gap:12, alignItems:'center', marginBottom:12 }}>
          <img src={item.image} alt="" style={{ width:80, height:60, objectFit:'cover' }} />
          <div style={{ flex:1 }}>
            <div>{item.title}</div>
            <div>₹{item.price.toFixed(2)}</div>
          </div>
          <input type="number" value={item.qty} min="1" onChange={e=> dispatch({ type: 'UPDATE_QTY', id: item._id, qty: +e.target.value })} style={{ width:70 }} />
          <button onClick={()=> dispatch({ type: 'REMOVE', id: item._id })}>Remove</button>
        </div>
      ))}
      <h3>Total: ₹{total.toFixed(2)}</h3>
      <button onClick={placeOrder}>Place order</button>
    </div>
  );
}

