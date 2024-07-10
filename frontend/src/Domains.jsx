import { useStore } from "./StoreProvider"

function Domains() {
  const { config, setConfig} = useStore()
  const { domains } = config

  const addDomain = () => {
    setConfig(config => {
      const newDomains = [...config.domains, {domain_name: '', date: ''}]
      return {...config, domains: newDomains}
    })
  }
  
  const removeDomain = index => {
    setConfig(config => {
      const newDomains = [...config.domains]
      newDomains.splice(index, 1)
      return {...config, domains: newDomains }
    })
  }

  const updateDomain = (index, field, value) => {
    setConfig(prevConfig => {
      const newDomains = [...prevConfig.domains];
      newDomains[index] = { ...newDomains[index], [field]: value };
      return {...config, domains: newDomains }
    });
  };

  return <div className="relative bg-base-100 shadow-xl p-2 card mb-2">
    <div className='card-body grid grid-cols-6'>
      {domains && domains.map((domain, index) => {
        return <div key={index} className="col-span-6 relative">
          <div className='grid grid-cols-6 gap-4'>
            <div className="col-span-3">
              <input 
                type="text" 
                value={domain.domain_name}
                onChange={e => updateDomain(index, 'domain_name', e.target.value)}
                className="input input-bordered input-md w-full" 
              />
            </div>
            <div className="col-span-2">
              <input 
                type="text"
                value={domain.date}
                onChange={e => updateDomain(index, 'date', e.target.value)}
                className="input input-bordered input-md w-full" 
              />
            </div>
            <div className="col-span-1">
              <button onClick={() => removeDomain(index)} className='btn btn-error btn-sm w-full'>
                <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor" className="size-6">
                  <path strokeLinecap="round" strokeLinejoin="round" d="M6 18 18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
          </div>
        </div>
      })}
    </div>
    <button onClick={addDomain} className="btn btn-accent">
      Agregar Dominio
      <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth="1.5" stroke="currentColor" className="size-6">
        <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v6m3-3H9m12 0a9 9 0 1 1-18 0 9 9 0 0 1 18 0Z" />
      </svg>
    </button>
  </div>
}

export default Domains
