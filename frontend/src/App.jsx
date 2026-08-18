import { Link, Route, Routes } from "react-router-dom";

function Home() {
  return <h1>Legal Data</h1>;
}

export default function App() {
  return (
    <>
      <nav>
        <Link to="/">Home</Link>
      </nav>
      <main>
        <Routes>
          <Route path="/" element={<Home />} />
        </Routes>
      </main>
    </>
  );
}
