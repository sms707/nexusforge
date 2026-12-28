export function Home() {
  return (
    <div className="max-w-3xl mx-auto text-center py-16">
      <h1 className="text-4xl font-bold mb-4">NexusForge</h1>
      <p className="text-lg text-gray-600 mb-8">
        Open-source knowledge engine for AI agents.
        Compile documents into structured knowledge manifests
        and query them with a single API call.
      </p>
      <div className="grid grid-cols-3 gap-4 text-left">
        <div className="bg-white rounded-lg shadow p-4">
          <h3 className="font-semibold">📄 Ingest</h3>
          <p className="text-sm text-gray-500">Upload PDFs, Markdown, JSON, CSV</p>
        </div>
        <div className="bg-white rounded-lg shadow p-4">
          <h3 className="font-semibold">🧠 Compile</h3>
          <p className="text-sm text-gray-500">Extract entities, relationships, answer shapes</p>
        </div>
        <div className="bg-white rounded-lg shadow p-4">
          <h3 className="font-semibold">🔍 Query</h3>
          <p className="text-sm text-gray-500">Single-call typed answers with citations</p>
        </div>
      </div>
    </div>
  )
}
