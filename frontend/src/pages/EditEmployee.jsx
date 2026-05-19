import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import API from "../api/axiosInstance";
import Navbar from "../components/Navbar";

function EditEmployee() {
  const { id } = useParams();
  const navigate = useNavigate();

  const [form, setForm] = useState({
    username: "",
    email: "",
  });

  const [error, setError] = useState("");

  useEffect(() => {
    const fetchEmployee = async () => {
      try {
        const res = await API.get(`/employees/${id}/`);

        setForm({
          username: res.data.username,
          email: res.data.email,
        });
      } catch (err) {
        setError("Employee data load nahi hua");
      }
    };

    fetchEmployee();
  }, [id]);

  const handleChange = (e) => {
    setForm({
      ...form,
      [e.target.name]: e.target.value,
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    try {
      await API.put(`/employees/${id}/`, form);
      navigate("/dashboard");
    } catch (err) {
      setError("Update failed");
    }
  };

  return (
    <>
      <Navbar />

      <div className="form-container">
        <form className="form-card" onSubmit={handleSubmit}>
          <h2>Edit Employee</h2>

          {error && <p className="error">{error}</p>}

          <input
            name="username"
            placeholder="Username"
            value={form.username}
            onChange={handleChange}
            required
          />

          <input
            name="email"
            type="email"
            placeholder="Email"
            value={form.email}
            onChange={handleChange}
            required
          />

          <button type="submit">Update Employee</button>
        </form>
      </div>
    </>
  );
}

export default EditEmployee;