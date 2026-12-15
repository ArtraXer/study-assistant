import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.tsx'
import { ServerNotice } from './ServerNotice.tsx'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
    <ServerNotice />
  </StrictMode>,
)
