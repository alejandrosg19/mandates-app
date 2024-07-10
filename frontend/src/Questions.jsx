import { useStore } from "./StoreProvider";

function Questions() {
  const { config, setConfig, loading, error } = useStore();
  const { questions } = config

  const addQuestion = () => {
    const newQuestions = [...questions, {}]
    setConfig({...config, questions: newQuestions })
  }

  const removeQuestion = index => {
    setConfig(config => {
      const newQuestions = [...config.questions]
      newQuestions.splice(index, 1)
      return {...config, questions: newQuestions }
    })
  }

  const updateQuestion = (index, field, value) => {
    setConfig(prevConfig => {
      const newQuestions = [...prevConfig.questions];
      newQuestions[index] = { ...newQuestions[index], [field]: value };
      return {...config, questions: newQuestions }
    });
  };

  return <div >
    {loading && 
      <span className="loading loading-spinner loading-lg"></span>
    }
    {error && 
      <span className="text-error">{ error }</span>
    }
    {!loading && questions.map((question, index) => {
      return <div key={index}>
        <div className="relative bg-base-100 shadow-xl p-2 card mb-2">
          <div className='card-body'>
            <button onClick={() => removeQuestion(index)}  className='absolute top-4 right-4 btn btn-error btn-sm'>
              <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor" className="size-6">
                <path strokeLinecap="round" strokeLinejoin="round" d="M6 18 18 6M6 6l12 12" />
              </svg>
            </button>
            <div className="grid grid-cols-6 gap-4">
              <div className="col-span-6">
                <label className="form-control w-full">
                  <div className="label">
                    <span className="label-text">Pregunta</span>
                  </div>
                  <textarea 
                    type="text" 
                    value={question.text}
                    onChange={(e) => updateQuestion(index, "text", e.target.value)} 
                    className="textarea textarea-bordered"
                  />
                </label>
              </div>

              <div className="col-span-6">
                <label className="form-control w-full">
                  <div className="label">
                    <span className="label-text">Campo de resultado</span>
                  </div>
                  <input 
                    type="text" 
                    value={question.field}
                    onChange={(e) => updateQuestion(index, "field", e.target.value)} 
                    className="input input-bordered input-md w-full" 
                  />
                </label>
              </div>
              <div className="col-span-6 flex space-x-4">
                <div className="form-control">
                  <label className="label cursor-pointer">
                    <input 
                      onChange={e => updateQuestion(index, 'yesOrNo', e.target.checked)} 
                      checked={question.yesOrNo} type="checkbox" 
                      className="checkbox mr-2" 
                    />
                    <span className="label-text">Responder solo 'Sí' o 'No'</span>
                  </label>
                </div>
                <div className="form-control">
                  <label className="label cursor-pointer">
                    <input 
                      onChange={e => updateQuestion(index, 'deleteMessages', e.target.checked)} 
                      checked={question.deleteMessages} type="checkbox" 
                      className="checkbox mr-2" 
                    />
                    <span className="label-text">Eliminar mensajes anteriores</span>
                  </label>
                </div>
              </div>
              <div className="col-span-6">
                <label className="form-control w-full">
                  <div className="label">
                    <span className="label-text">Prompt adicional</span>
                  </div>
                  <textarea 
                    type="text" 
                    value={question.prompt}
                    onChange={(e) => updateQuestion(index, "prompt", e.target.value)} 
                    className="textarea textarea-bordered"
                  />
                </label>
              </div>
            </div>
          </div>
        </div>
      </div>
    })}
    <div className="flex justify-end mt-2">
      <button onClick={addQuestion} className="btn btn-accent">
        Agregar Pregunta
        <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth="1.5" stroke="currentColor" className="size-6">
          <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v6m3-3H9m12 0a9 9 0 1 1-18 0 9 9 0 0 1 18 0Z" />
        </svg>
      </button>
    </div>
  </div>
}

export default Questions;
