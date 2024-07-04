import Config from './Config'
import axios from 'axios'
import { BrowserRouter as Router, Routes, Route, Link, useNavigate } from 'react-router-dom';
import ViewMandate from './ViewMandate';
import { useEffect, useState } from 'react';

const Home = () =>  {
    const navigate = useNavigate()
    const [loading, setLoading] = useState(false)
    const [latestTasks, setLatestsTasks] = useState([]);
    const [loadingLatestsTasks, setLoadingLatestsTasks] = useState(true);

    useEffect(() => {
        setLoadingLatestsTasks(true)
        const getLatestsTasks = async () => {
            const res = await axios.get('/mandates/latest_tasks').finally(() => setLoadingLatestsTasks(false))
            setLatestsTasks(res.data)
        }

        getLatestsTasks()
    }, [])


    const generate = async () => {
        setLoading(true)
        const res = await axios.post('/mandates/start-task')
        navigate(`mandate/${res.data.id}`)
        setLoading(false)
    }

    const getStatusText = status => {
        let texts = {
            'queued': 'Encolado',
            'started': 'Generando',
            'failed': 'Fallido',
            'finished': 'Finalizado',
        }

        if (texts.hasOwnProperty(status)) {
            return texts[status]
        }

        return status
    }

    const getBadgeClass = status => {
        let texts = {
            'queued': 'badge-info',
            'started': 'badge-info',
            'failed': 'badge-error',
            'finished': 'badge-success',
        }

        if (texts.hasOwnProperty(status)) {
            return texts[status]
        }

        return 'badge-warning'
    }

    return <div>
        <div className='flex justify-center'>
            {loading ? 
                <span className="loading loading-spinner loading-lg"></span> :
                <button onClick={generate} className="btn btn-primary">Generar</button>
            }
        </div>
        <div className='mt-10'>
            <div className='text-lg font-semibold'>Ultimas Generaciónes</div>
            {loadingLatestsTasks ?
                <div className='flex items-center'>
                    <span className="loading loading-spinner loading-lg mx-auto"></span>
                </div> :
                latestTasks.map(task => {
                    return <div>
                        <div className="card bg-base-100 shadow-xl mt-4">
                          <div className="card-body">
                            <h2 className="card-title">{ task.id }</h2>
                            <p>{ task.queued_at }</p>
                              <div className={"badge gap-2 " + getBadgeClass(task.status) }>
                                  { getStatusText(task.status) }
                              </div>
                            <div className="card-actions justify-end">
                                <Link to={"/mandates/mandate/" + task.id}>
                                    <button className="btn btn-primary">Ver</button>
                                </Link>
                            </div>
                          </div>
                        </div>
                    </div>
                })
            }
        </div>
    </div>
}

function Mandates() {
    return <Router>
        <div className="hero bg-base-200">
            <div className="hero-content text-center">
                <div className="max-w-md">
                    <h1 className="text-5xl font-bold">Mandates</h1>
                    <div className="flex-1 mt-4">
                        <Link to="/mandates" className="btn bg-base-100 text-xl">Inicio</Link>
                    </div>
                </div>
            </div>

            <div className="flex justify-end px-4 w-full">
                <Link to="/mandates/configuration">
                    <label htmlFor="config" className="btn btn-accent">
                        <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor" className="size-6">
                            <path strokeLinecap="round" strokeLinejoin="round" d="M9.594 3.94c.09-.542.56-.94 1.11-.94h2.593c.55 0 1.02.398 1.11.94l.213 1.281c.063.374.313.686.645.87.074.04.147.083.22.127.325.196.72.257 1.075.124l1.217-.456a1.125 1.125 0 0 1 1.37.49l1.296 2.247a1.125 1.125 0 0 1-.26 1.431l-1.003.827c-.293.241-.438.613-.43.992a7.723 7.723 0 0 1 0 .255c-.008.378.137.75.43.991l1.004.827c.424.35.534.955.26 1.43l-1.298 2.247a1.125 1.125 0 0 1-1.369.491l-1.217-.456c-.355-.133-.75-.072-1.076.124a6.47 6.47 0 0 1-.22.128c-.331.183-.581.495-.644.869l-.213 1.281c-.09.543-.56.94-1.11.94h-2.594c-.55 0-1.019-.398-1.11-.94l-.213-1.281c-.062-.374-.312-.686-.644-.87a6.52 6.52 0 0 1-.22-.127c-.325-.196-.72-.257-1.076-.124l-1.217.456a1.125 1.125 0 0 1-1.369-.49l-1.297-2.247a1.125 1.125 0 0 1 .26-1.431l1.004-.827c.292-.24.437-.613.43-.991a6.932 6.932 0 0 1 0-.255c.007-.38-.138-.751-.43-.992l-1.004-.827a1.125 1.125 0 0 1-.26-1.43l1.297-2.247a1.125 1.125 0 0 1 1.37-.491l1.216.456c.356.133.751.072 1.076-.124.072-.044.146-.086.22-.128.332-.183.582-.495.644-.869l.214-1.28Z" />
                            <path strokeLinecap="round" strokeLinejoin="round" d="M15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0Z" />
                        </svg>
                    </label>
                </Link>
            </div>
        </div>
        <div className='mt-10 flex justify-center'>
            <Routes>
                <Route path='/mandates' element={<Home />} />
                <Route path='/mandates/configuration' element={<Config />} />
                <Route path='/mandates/mandate/:id' element={<ViewMandate />} />
            </Routes>
        </div>
    </Router>
}

export default Mandates;
