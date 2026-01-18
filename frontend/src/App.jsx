import { useAuth } from "react-oidc-context";
import { useState } from "react";

function App() {
  const auth = useAuth();
  const [userData, setUserData] = useState("");

  const callBackend = async () => {
    try {
      const response = await fetch("http://localhost:8000/secure", {
        headers: {
          Authorization: `Bearer ${auth.user?.access_token}`,
        },
      });
      const result = await response.json();
      setUserData(JSON.stringify(result, null, 2));
    } catch (error) {
      console.error(error);
    }
  };

  if (auth.isLoading) return <div>Loading...</div>;

  if (!auth.isAuthenticated) {
    return (
      <div>
        <h1>Welcome!</h1>
        <button onClick={() => auth.signinRedirect()}>Log in with Keycloak</button>
      </div>
    );
  }

  return (
    <div>
      <h1>Hello, {auth.user?.profile.preferred_username}</h1>
      <button onClick={() => auth.removeUser()}>Log out</button>

      <hr />

      <button onClick={callBackend}>Call Secure API</button>
      <pre>{userData}</pre>
    </div>
  );
}

export default App;