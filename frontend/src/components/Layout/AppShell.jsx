import TopBar from './TopBar'
import StatusBar from './StatusBar'

export default function AppShell({ children }) {
  return (
    <>
      <TopBar />
      <main className="min-h-screen pt-14 pb-8 px-6 max-w-6xl mx-auto">
        {children}
      </main>
      <StatusBar />
    </>
  )
}
