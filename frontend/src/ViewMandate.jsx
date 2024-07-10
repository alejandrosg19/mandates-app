import { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import axios from 'axios'

function ViewMandate() {
    const { id } = useParams()
    const [loading, setLoading] = useState(false)
    const [config, setConfig] = useState(null)
    const [status, setStatus] = useState(null)
    const [progress, setProgress] = useState(null)
    const [results, setResults] = useState(null)
    const [filters, setFilters] = useState({});


    useEffect(() => {
        setLoading(true)
        const fetchMandate = async () => {
            const res = await axios.get(`/mandates/get_task/${id}`)
            const { config, status, progress, results = null } = res.data
            setConfig(config)
            setStatus(status)
            setProgress(progress)
            setResults(results)

            setLoading(false)
        }

        fetchMandate()
    }, [id])

    useEffect(() => {
        let intervalId;
        let isMounted = true;

        const fetchMandate = async () => {
            try {
                const res = await axios.get(`/mandates/get_task/${id}`);
                const { config: newConfig, status: newStatus, progress: newProgress, result: newResults = null } = res.data;

                if (isMounted) {
                    setConfig(newConfig);
                    setStatus(newStatus);
                    setProgress(newProgress);
                    setResults(newResults);
                    setLoading(false);
                    if (newStatus == 'finished' && intervalId != null) {
                        clearInterval(intervalId)
                    }
                }
            } catch (error) {
                console.error('Error fetching mandate:', error);
                if (isMounted) {
                    setLoading(false);
                }
            }
        };

        // Initial fetch
        fetchMandate();

        // Set up interval for subsequent fetches
        intervalId = setInterval(fetchMandate, 1000);

        // Cleanup function
        return () => {
            isMounted = false;
            clearInterval(intervalId);
        };
    }, [id]);

    useEffect(() => {
        if (results && config) {
            const initialFilters = {
                date: '',
                brand: '',
                file_name: '',
                ...config.questions.reduce((acc, q) => ({ ...acc, [q.field]: '' }), {})
            };
            setFilters(initialFilters);
        }
    }, [results, config]);


    const getUniqueValues = (field) => {
      const uniqueValues = new Set(results?.map(r => r[field]) || []);
      return Array.from(uniqueValues).sort();
    }

    const filteredResults = results?.filter(r => 
        (filters.date === '' || r.date === filters.date) &&
        (filters.brand === '' || r.brand === filters.brand) &&
        (filters.file_name === '' || r.file_name === filters.file_name) &&
        config.questions.every(q => 
            filters[q.field] === '' || r[q.field].toString() === filters[q.field]
        )
    ).sort((a,b) => (a.brand > b.brand) ? 1 : ((b.brand > a.brand) ? -1 : 0));
    const brandCounts = filteredResults?.reduce((counts, obj) => {
        counts[obj.brand] = (counts[obj.brand] || 0) + 1;
        return counts;
    }, {})

    const getLogo = brand => {
        if (brand == 'visa') {
            return <svg version="1.1" id="Layer_1" x="0px" y="0px" viewBox="0 0 3384.54 2077.85" style={{'enableBackground':'new 0 0 3384.54 2077.85'}} xmlSpace="preserve" sodipodi:docname="Visa_Brandmark_Blue_RGB_2021.svgz" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" xmlns:sodipodi="http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd" xmlns="http://www.w3.org/2000/svg" xmlns:svg="http://www.w3.org/2000/svg"><defs
                id="defs9" /><sodipodi:namedview id="namedview7" pagecolor="#ffffff" bordercolor="#000000" borderopacity="0.25" inkscape:showpageshadow="2" inkscape:pageopacity="0.0" inkscape:pagecheckerboard="0" inkscape:deskcolor="#d1d1d1" />
                <path style={{fill: '#1434CB'}} d="M1461.26,739.84l-251.37,599.74h-164l-123.7-478.62c-7.51-29.48-14.04-40.28-36.88-52.7  c-37.29-20.23-98.87-39.21-153.05-50.99l3.68-17.43h263.99c33.65,0,63.9,22.4,71.54,61.15l65.33,347.04l161.46-408.2H1461.26z   M2103.84,1143.77c0.66-158.29-218.88-167.01-217.37-237.72c0.47-21.52,20.96-44.4,65.81-50.24c22.23-2.91,83.48-5.13,152.95,26.84  l27.25-127.18c-37.33-13.55-85.36-26.59-145.12-26.59c-153.35,0-261.27,81.52-262.18,198.25c-0.99,86.34,77.03,134.52,135.81,163.21  c60.47,29.38,80.76,48.26,80.53,74.54c-0.43,40.23-48.23,57.99-92.9,58.69c-77.98,1.2-123.23-21.1-159.3-37.87l-28.12,131.39  c36.25,16.63,103.16,31.14,172.53,31.87C1996.72,1348.96,2103.34,1268.45,2103.84,1143.77 M2508.78,1339.58h143.49l-125.25-599.74  h-132.44c-29.78,0-54.9,17.34-66.02,44l-232.81,555.74h162.91L2291,1250h199.05L2508.78,1339.58z M2335.67,1127.08l81.66-225.18  l47,225.18H2335.67z M1682.93,739.84l-128.29,599.74H1399.5l128.34-599.74H1682.93z" id="path4" />
            </svg>

        }

        return <svg xmlns="http://www.w3.org/2000/svg" width="2.11676in" height="1.5in" viewBox="0 0 152.407 108">
            <g>
                <rect width="152.407" height="108" style={{fill: 'none'}}/>
                <g>
                    <rect x="60.4117" y="25.6968" width="31.5" height="56.6064" style={{fill: '#ff5f00'}}/>
                    <path d="M382.20839,306a35.9375,35.9375,0,0,1,13.7499-28.3032,36,36,0,1,0,0,56.6064A35.938,35.938,0,0,1,382.20839,306Z" transform="translate(-319.79649 -252)" style={{fill: '#eb001b'}}/>
                    <path d="M454.20349,306a35.99867,35.99867,0,0,1-58.2452,28.3032,36.00518,36.00518,0,0,0,0-56.6064A35.99867,35.99867,0,0,1,454.20349,306Z" transform="translate(-319.79649 -252)" style={{fill: '#f79e1b'}}/>
                    <path d="M450.76889,328.3077v-1.1589h.4673v-.2361h-1.1901v.2361h.4675v1.1589Zm2.3105,0v-1.3973h-.3648l-.41959.9611-.41971-.9611h-.365v1.3973h.2576v-1.054l.3935.9087h.2671l.39351-.911v1.0563Z" transform="translate(-319.79649 -252)" style={{fill: '#f79e1b'}}/>
                </g>
            </g>
        </svg>

    }

    const getYesOrNoIcon = field => {
        if (field == 'Sí') {
            return <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" className="w-10 h-10 text-success mx-auto">
                <path fillRule="evenodd" d="M2.25 12c0-5.385 4.365-9.75 9.75-9.75s9.75 4.365 9.75 9.75-4.365 9.75-9.75 9.75S2.25 17.385 2.25 12Zm13.36-1.814a.75.75 0 1 0-1.22-.872l-3.236 4.53L9.53 12.22a.75.75 0 0 0-1.06 1.06l2.25 2.25a.75.75 0 0 0 1.14-.094l3.75-5.25Z" clipRule="evenodd" />
            </svg>
        } 
        return <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" className="w-10 h-10 text-error mx-auto">
          <path fillRule="evenodd" d="M12 2.25c-5.385 0-9.75 4.365-9.75 9.75s4.365 9.75 9.75 9.75 9.75-4.365 9.75-9.75S17.385 2.25 12 2.25Zm-1.72 6.97a.75.75 0 1 0-1.06 1.06L10.94 12l-1.72 1.72a.75.75 0 1 0 1.06 1.06L12 13.06l1.72 1.72a.75.75 0 1 0 1.06-1.06L13.06 12l1.72-1.72a.75.75 0 1 0-1.06-1.06L12 10.94l-1.72-1.72Z" clipRule="evenodd" />
        </svg>
    }

    return <div>
        {loading && <span className="loading loading-spinner loading-lg"></span>}
        {!loading && <div>
            <div className='inline-block mx-auto'>
                <p>
                    { status == 'queued' && "Iniciando Generacion..."}
                    { status == 'started' && "Generando..."}
                    { status == 'finished' && ""}
                    { status == 'failed' && ""}
                </p>
                {status == 'failed' &&
                    <div role="alert" className="alert alert-error">
                      <svg
                        xmlns="http://www.w3.org/2000/svg"
                        className="h-6 w-6 shrink-0 stroke-current"
                        fill="none"
                        viewBox="0 0 24 24">
                        <path
                          strokeLinecap="round"
                          strokeLinejoin="round"
                          strokeWidth="2"
                          d="M10 14l2-2m0 0l2-2m-2 2l-2-2m2 2l2 2m7-2a9 9 0 11-18 0 9 9 0 0118 0z" />
                      </svg>
                      <span>Ocurrió un error al generar</span>
                    </div>
                }
                { ['queued', 'started'].includes(status) &&
                    <progress className="progress progress-primary w-56" value={status == 'queued' ? null : progress} max="100"></progress>
                }
            </div>
            <div className="overflow-x-auto">
                {results &&
                <table className="table bg-base-200 border border-mandate-gray">
                    <thead>
                        <tr>
                            <th>
                                <select value={filters.brand} onChange={(e) => setFilters({...filters, brand: e.target.value})}>
                                    <option value="">Todos</option>
                                    {getUniqueValues('brand').map(brand => (
                                        <option key={brand} value={brand}>{brand}</option>
                                    ))}
                                </select>
                            </th>
                            <th>
                                <select value={filters.date} onChange={(e) => setFilters({...filters, date: e.target.value})}>
                                    <option value="">Todos</option>
                                    {getUniqueValues('date').map(date => (
                                        <option key={date} value={date}>{date}</option>
                                    ))}
                                </select>
                            </th>
                            <th>
                                <select value={filters.file_name} onChange={(e) => setFilters({...filters, file_name: e.target.value})}>
                                    <option value="">Todos</option>
                                    {getUniqueValues('file_name').map(file_name => (
                                        <option key={file_name} value={file_name}>{file_name}</option>
                                    ))}
                                </select>
                            </th>
                            {config?.questions.map(q => (
                                <th key={q.field}>
                                    {q.yesOrNo &&
                                        <select 
                                            value={filters[q.field]} 
                                            onChange={(e) => setFilters({...filters, [q.field]: e.target.value})}
                                        >
                                            <option value="">Todos</option>
                                            {getUniqueValues(q.field).map(value => (
                                                <option key={value} value={value}>{value}</option>
                                            ))}
                                        </select>
                                    }
                                </th>
                            ))}
                            <th></th> {/* No filter for Assistant column */}
                        </tr>
                        <tr className='bg-blue-meli text-white text-xl font-extrabold'>
                            <th>Bandera</th>
                            <th>Fecha</th>
                            <th>Documento</th>
                            {config.questions.map(q => {
                                return <th key={q.field}>{q.field}</th>
                            })}
                            <th>Asistente</th>
                        </tr>
                    </thead>
                    <tbody className='bg-white'>
                        {filteredResults.map((r, index) => {
                            let assistantUrl = r.assistant_url
                            if (assistantUrl.includes('{')) {
                                let domainJson = assistantUrl.replace('https://insights-webchat.adminml.com/webchat/', '').replaceAll("'", '"')
                                let domainObject = JSON.parse(domainJson)
                                assistantUrl = 'https://insights-webchat.adminml.com/webchat/' + domainObject['domain_name']
                            }

                            return <tr key={index}>
                                {(index == 0 || r.brand != filteredResults[index-1].brand) &&
                                    <td className='border-2 border-mandate-gray align-top' rowSpan={brandCounts[r.brand]}>
                                        <div className=''>{getLogo(r.brand)}</div>
                                    </td>
                                }
                                <td className='border-2 border-mandate-gray'>{ r.date }</td>
                                <td className='border-2 border-mandate-gray'><a className='link link-primary' target='_blank' href={r.file_url}>{ r.file_name }</a></td>
                                {config.questions.map(q => {
                                    return <td className='border-2 border-mandate-gray' key={q.field}>
                                        {q.yesOrNo ? getYesOrNoIcon(r[q.field]) : r[q.field]}
                                    </td>

                                })}
                                <td className='border-2 border-mandate-gray align-middle'><a className='link link-info' target='_blank' href={assistantUrl}>
                                    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" className="h-10 w-10 mx-auto">
                                      <path d="M4.913 2.658c2.075-.27 4.19-.408 6.337-.408 2.147 0 4.262.139 6.337.408 1.922.25 3.291 1.861 3.405 3.727a4.403 4.403 0 0 0-1.032-.211 50.89 50.89 0 0 0-8.42 0c-2.358.196-4.04 2.19-4.04 4.434v4.286a4.47 4.47 0 0 0 2.433 3.984L7.28 21.53A.75.75 0 0 1 6 21v-4.03a48.527 48.527 0 0 1-1.087-.128C2.905 16.58 1.5 14.833 1.5 12.862V6.638c0-1.97 1.405-3.718 3.413-3.979Z" />
                                      <path d="M15.75 7.5c-1.376 0-2.739.057-4.086.169C10.124 7.797 9 9.103 9 10.609v4.285c0 1.507 1.128 2.814 2.67 2.94 1.243.102 2.5.157 3.768.165l2.782 2.781a.75.75 0 0 0 1.28-.53v-2.39l.33-.026c1.542-.125 2.67-1.433 2.67-2.94v-4.286c0-1.505-1.125-2.811-2.664-2.94A49.392 49.392 0 0 0 15.75 7.5Z" />
                                    </svg>
                                </a></td>
                            </tr>
                        })}
                    </tbody>
                </table>
                }
            </div>
        </div> 
        }
    </div>
}
export default ViewMandate
