import { Link, useNavigate } from "react-router-dom";

function Navbar() {
  const navigate = useNavigate();

  const logout = () => {
    localStorage.removeItem("access");
    localStorage.removeItem("refresh");
    navigate("/login");
  };

  return (
    <nav className="navbar">
      <h2>Employee Asset System</h2>

      <div>
        <Link to="/dashboard">Dashboard</Link>
        <Link to="/add-employee">Add Employee</Link>
        <Link to="/assets">View Assets</Link>

        <button onClick={logout} className="logout-btn">
          Logout
        </button>
      </div>
    </nav>
  );
}

export default Navbar;