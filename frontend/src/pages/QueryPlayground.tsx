import { useState } from 'react'

export function QueryPlayground() {
  const [query, setQuery] = useState('')
  const [result, setResult] = useState<string | null>(null)

  const handleQuery = async () => {
    setResult('Query engine coming in Phase 2...')
  }

  return (
    <div className="max-w-3xl mx-auto">
      <h1 className="text-2xl font-bold mb-4">Query Playground</h1>
      <textarea
        className="w-full border rounded-lg p-3 mb-4"
        rows={3}
        placeholder="Ask a question about your compiled knowledge..."
        value={query}
        onChange={(e) => setQuery(e.target.value)}
      />
      <button
        onClick={handleQuery}
        className="bg-indigo-600 text-white px-6 py-2 rounded-lg hover:bg-indigo-700"
      >
        Query
      </button>
      {result && (
        <div className="mt-4 bg-white rounded-lg shadow p-4">
          <pre className="whitespace-pre-wrap">{result}</pre>
        </div>
      )}
    </div>
  )
}
