import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import API from "../api/axiosInstance";
import Navbar from "../components/Navbar";

function Dashboard() {
  const [employees, setEmployees] = useState([]);
  const [error, setError] = useState("");

  const fetchEmployees = async () => {
    try {
      const res = await API.get("/employees/");
      setEmployees(res.data);
    } catch (err) {
      setError("Employees load nahi ho pa rahe");
    }
  };

  useEffect(() => {
    fetchEmployees();
  }, []);

  const deleteEmployee = async (id) => {
    const confirmDelete = window.confirm(
      "Kya aap employee delete karna chahte hain?"
    );

    if (!confirmDelete) return;

    try {
      await API.delete(`/employees/${id}/`);
      fetchEmployees();
    } catch (err) {
      alert("Delete failed");
    }
  };

  return (
    <>
      <Navbar />

      <div className="container">
        <div className="page-header">
          <h2>Employee Dashboard</h2>

          <Link to="/add-employee" className="btn primary">
            Add Employee
          </Link>
        </div>

        {error && <p className="error">{error}</p>}

        <div className="table-wrapper">
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Username</th>
                <th>Email</th>
                <th>Actions</th>
              </tr>
            </thead>

            <tbody>
              {employees.length > 0 ? (
                employees.map((emp) => (
                  <tr key={emp.id}>
                    <td>{emp.id}</td>
                    <td>{emp.username}</td>
                    <td>{emp.email}</td>

                    <td className="actions">
                      <Link className="btn view" to={`/employee/${emp.id}`}>
                        View
                      </Link>

                      <Link
                        className="btn edit"
                        to={`/employee/edit/${emp.id}`}
                      >
                        Update
                      </Link>

                      <button
                        className="btn delete"
                        onClick={() => deleteEmployee(emp.id)}
                      >
                        Delete
                      </button>

                      <Link
                        className="btn asset"
                        to={`/employee/${emp.id}/add-asset`}
                      >
                        Add Assets
                      </Link>

                      <Link
                        className="btn asset"
                        to={`/employee/${emp.id}/asset`}
                      >
                        View Assets
                      </Link>



                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan="4" className="no-data">
                    No employees found
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </>
  );
}

export default Dashboard;