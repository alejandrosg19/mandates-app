import { useEffect, useState } from "react";
import Questions from "./Questions"
import { useStore } from "./StoreProvider"
import axios from 'axios'
import Domains from "./Domains";

function Config() {
  const { config } = useStore();
  const [saving, setSaving] = useState(false)
  const [toastMessage, setToastMessage] = useState('')
  const save = async () => {
    setSaving(true)
    const res = axios.post('/mandates/config', config)
    setToastMessage('Configuración guardada.')
    setSaving(false)
  }

  useEffect(() => {
    if (!toastMessage) {
      return
    }

    const timeoutId = setTimeout(() => setToastMessage(''), 2*1000)

    return () => clearTimeout(timeoutId)
  }, [toastMessage])

  return <div className="w-full text-center max-w-5xl mx-auto py-10">
    {/* domains */} 
    {/* Prompt */}
    <div>
      <h3 className="text-3xl bold mb-2">Preguntas</h3>
      <Questions />
    </div>
    <div className="mt-2">
      <h3 className="text-3xl bold mb-2">Dominios</h3>
      <Domains />
    </div>
    <button disabled={saving} onClick={save} className="btn btn-primary mt-4">Guardar</button>
    {toastMessage &&
        <div className="toast toast-end">
        <div className="alert alert-info">
          <span>{toastMessage}</span>
        </div>
      </div>
    }
  </div>
}

export default Config
