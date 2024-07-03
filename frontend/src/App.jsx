import './App.css'
import { StoreProvider } from './StoreProvider'
import Mandates from './Mandates'


function App() {
  return (
    <StoreProvider>
      <div className="max-w-full px-10 mb-10">
        <Mandates />
      </div>
    </StoreProvider>
  )
}

export default App
