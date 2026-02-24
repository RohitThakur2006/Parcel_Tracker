import { useState, useEffect } from 'react'
import './App.css'

function App() {
  const [packages, setPackages] = useState([])
  const [newTracking, setNewTracking] = useState('')

  useEffect(() => {
    fetch('http://localhost:8000/api/packages/')
      .then(response => response.json())
      .then(data => setPackages(data))
  }, [])

  const handleAddPackage = (e) => {
    e.preventDefault() 

    fetch('http://localhost:8000/api/packages/', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ 
        tracking_number: newTracking,
        user: 1 
      })
    })
      .then(response => response.json())
      .then(data => {
        setPackages([...packages, data])
        setNewTracking('') 
      })
  }

  // NEW CHUNK: The function to delete a package
  const handleDeletePackage = (id) => {
    fetch(`http://localhost:8000/api/packages/${id}/`, {
      method: 'DELETE',
    })
    .then((response) => {
      // If Django successfully deleted it, remove it from our React screen
      if (response.ok) {
        setPackages(packages.filter(pkg => pkg.id !== id))
      }
    })
  }

  return (
    <div>
      <h1>Parcel Tracker Dashboard</h1>

      <form onSubmit={handleAddPackage} style={{ marginBottom: '20px' }}>
        <input 
          type="text" 
          placeholder="Enter tracking number" 
          value={newTracking}
          onChange={(e) => setNewTracking(e.target.value)}
        />
        <button type="submit">Track Package</button>
      </form>
      
      {packages.map(pkg => (
        <div key={pkg.id} style={{ border: '1px solid gray', margin: '10px', padding: '10px' }}>
          <h3>Tracking: {pkg.tracking_number}</h3>
          <p>Status: {pkg.status}</p>
          
          {/* NEW CHUNK: The Delete Button */}
          <button 
            onClick={() => handleDeletePackage(pkg.id)} 
            style={{ backgroundColor: 'red', color: 'white', marginTop: '10px' }}
          >
            Delete
          </button>
        </div>
        
      ))}
    </div>
  )
}

export default App