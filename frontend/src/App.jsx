
import { useEffect, useState } from "react";
import axios from "axios";
import "./App.css";

const API_URL = "http://localhost:8000";

const DEFAULT_LOCATION = {
  city: "Hyderabad",
  latitude: 17.385,
  longitude: 78.4867,
};

function App() {
  const [location, setLocation] = useState(DEFAULT_LOCATION);
  const [weather, setWeather] = useState(null);
  const [forecast, setForecast] = useState(null);
  const [alerts, setAlerts] = useState([]);

  const [message, setMessage] = useState("");
  const [chatMessages, setChatMessages] = useState([]);
  const [conversation, setConversation] = useState([]);

  const [loadingWeather, setLoadingWeather] = useState(true);
  const [loadingChat, setLoadingChat] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    loadWeather(DEFAULT_LOCATION);
  }, []);

  async function loadWeather(selectedLocation) {
    try {
      setLoadingWeather(true);
      setError("");

      const params = {
        lat: selectedLocation.latitude,
        lon: selectedLocation.longitude,
        city: selectedLocation.city,
      };

      const currentResponse = await axios.get(
        API_URL + "/api/weather/current",
        { params }
      );

      const forecastResponse = await axios.get(
        API_URL + "/api/weather/forecast",
        { params }
      );

      let alertsData = [];

      try {
        const alertsResponse = await axios.get(
          API_URL + "/api/alerts",
          { params }
        );

        alertsData = alertsResponse.data.alerts || [];
      } catch (alertError) {
        console.log("Alerts endpoint unavailable.");
      }

      setWeather(currentResponse.data);
      setForecast(forecastResponse.data);
      setAlerts(alertsData);

    } catch (err) {
      console.error("Weather error:", err);

      setError(
        "Unable to load weather data. Make sure the backend is running."
      );
    } finally {
      setLoadingWeather(false);
    }
  }

  async function sendMessage() {
    const userMessage = message.trim();

    if (!userMessage || loadingChat) {
      return;
    }

    setChatMessages((previous) => [
      ...previous,
      {
        role: "user",
        text: userMessage,
      },
    ]);

    setMessage("");
    setLoadingChat(true);
    setError("");

    try {
      const response = await axios.post(
        API_URL + "/api/chat",
        {
          message: userMessage,
          conversation: conversation,
        }
      );

      const aiResponse =
        response.data.response ||
        "I couldn't generate a response.";

      setChatMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          text: aiResponse,
        },
      ]);

      setConversation((previous) => [
        ...previous,
        {
          role: "user",
          content: userMessage,
        },
        {
          role: "assistant",
          content: aiResponse,
        },
      ]);

      if (response.data.location) {
        const newLocation = {
          city: response.data.location.city,
          latitude: response.data.location.latitude,
          longitude: response.data.location.longitude,
        };

        setLocation(newLocation);

        await loadWeather(newLocation);
      }

    } catch (err) {
      console.error("Chat error:", err);

      setChatMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          text:
            "Sorry, I couldn't connect to WeatherGPT. Please make sure the backend is running.",
        },
      ]);
    } finally {
      setLoadingChat(false);
    }
  }

  function handleKeyDown(event) {
    if (event.key === "Enter") {
      event.preventDefault();
      sendMessage();
    }
  }

  function useExample(text) {
    setMessage(text);
  }

  function getWeatherIcon(condition = "") {
    const value = condition.toLowerCase();

    if (
      value.includes("thunder") ||
      value.includes("storm")
    ) {
      return "⛈️";
    }

    if (
      value.includes("rain") ||
      value.includes("drizzle")
    ) {
      return "🌧️";
    }

    if (value.includes("snow")) {
      return "❄️";
    }

    if (value.includes("cloud")) {
      return "☁️";
    }

    if (
      value.includes("clear") ||
      value.includes("sun")
    ) {
      return "☀️";
    }

    return "🌤️";
  }

  function formatDay(date, index) {
    if (index === 0) {
      return "Today";
    }

    if (index === 1) {
      return "Tomorrow";
    }

    return new Date(date).toLocaleDateString(
      "en-IN",
      {
        weekday: "short",
      }
    );
  }

  return (
    <div className="app">

      <header className="header">

        <div className="brand">

          <div className="brand-icon">
            🌦️
          </div>

          <div>
            <h1>WeatherGPT</h1>

            <p>
              Conversational Weather Intelligence
            </p>
          </div>

        </div>

        <div className="location-badge">
          📍 {location.city}
        </div>

      </header>


      <main className="container">

        <section className="hero">

          <div>

            <span className="eyebrow">
              REAL-TIME WEATHER INTELLIGENCE
            </span>

            <h2>
              Understand the weather.
              <br />
              Make better decisions.
            </h2>

            <p>
              Ask WeatherGPT about current conditions,
              forecasts, rain, wind, travel, and
              outdoor activities.
            </p>

          </div>

        </section>


        {error && (
          <div className="error-box">
            ⚠️ {error}
          </div>
        )}


        {loadingWeather ? (

          <div className="loading-card">
            Loading weather data...
          </div>

        ) : weather ? (

          <section className="weather-card">

            <div className="weather-main">

              <div className="weather-icon-large">
                {getWeatherIcon(weather.condition)}
              </div>

              <div>

                <div className="temperature">
                  {weather.temperature}
                  <span>°C</span>
                </div>

                <div className="condition">
                  {weather.condition}
                </div>

                <div className="feels">
                  Feels like {weather.feels_like}°C
                </div>

              </div>

            </div>


            <div className="weather-details">

              <div className="detail">
                <span>💧</span>

                <strong>
                  {weather.humidity}%
                </strong>

                <small>
                  Humidity
                </small>
              </div>


              <div className="detail">
                <span>💨</span>

                <strong>
                  {weather.wind_speed} km/h
                </strong>

                <small>
                  Wind
                </small>
              </div>


              <div className="detail">
                <span>🌧️</span>

                <strong>
                  {weather.rain_probability}%
                </strong>

                <small>
                  Rain Chance
                </small>
              </div>


              <div className="detail">
                <span>☀️</span>

                <strong>
                  {weather.uv_index}
                </strong>

                <small>
                  UV Index
                </small>
              </div>

            </div>

          </section>

        ) : null}


        {alerts.length > 0 && (

          <section className="alerts-section">

            <div className="section-heading">

              <span>
                WEATHER ALERTS
              </span>

              <h2>
                Stay informed
              </h2>

            </div>


            {alerts.map((alert, index) => (

              <div
                className="alert-card"
                key={index}
              >

                <div className="alert-title">
                  ⚠️ {alert.alert_type}
                </div>

                <p>
                  {alert.description}
                </p>

                <small>
                  💡 {alert.recommendation}
                </small>

              </div>

            ))}

          </section>

        )}


        <section className="chat-section">

          <div className="section-heading">

            <span>
              WEATHER ASSISTANT
            </span>

            <h2>
              Ask WeatherGPT
            </h2>

            <p>
              Get answers based on live weather
              and forecast data.
            </p>

          </div>


          <div className="chat-card">

            <div className="chat-messages">

              {chatMessages.length === 0 && (

                <div className="empty-chat">

                  <div className="assistant-icon">
                    🤖
                  </div>

                  <h3>
                    How can I help?
                  </h3>

                  <p>
                    Ask a question about the weather.
                  </p>


                  <div className="examples">

                    <button
                      onClick={() =>
                        useExample(
                          "What's the weather in Hyderabad?"
                        )
                      }
                    >
                      What's the weather in Hyderabad?
                    </button>


                    <button
                      onClick={() =>
                        useExample(
                          "Will it rain tomorrow in Hyderabad?"
                        )
                      }
                    >
                      Will it rain tomorrow?
                    </button>


                    <button
                      onClick={() =>
                        useExample(
                          "Should I carry an umbrella tomorrow in Hyderabad?"
                        )
                      }
                    >
                      Should I carry an umbrella?
                    </button>

                  </div>

                </div>

              )}


              {chatMessages.map((chat, index) => (

                <div
                  className={
                    "chat-message " + chat.role
                  }
                  key={index}
                >

                  <div className="message-label">

                    {chat.role === "user"
                      ? "You"
                      : "WeatherGPT"}

                  </div>

                  <div className="message-bubble">
                    {chat.text}
                  </div>

                </div>

              ))}


              {loadingChat && (

                <div className="chat-message assistant">

                  <div className="message-label">
                    WeatherGPT
                  </div>

                  <div className="message-bubble">
                    Checking the weather...
                  </div>

                </div>

              )}

            </div>


            <div className="chat-input">

              <input
                type="text"
                placeholder="Ask WeatherGPT anything..."
                value={message}
                onChange={(event) =>
                  setMessage(event.target.value)
                }
                onKeyDown={handleKeyDown}
                disabled={loadingChat}
              />


              <button
                onClick={sendMessage}
                disabled={
                  loadingChat ||
                  !message.trim()
                }
              >
                {loadingChat
                  ? "..."
                  : "Send →"}
              </button>

            </div>

          </div>

        </section>


        {forecast &&
          forecast.daily &&
          forecast.daily.length > 0 && (

          <section className="forecast-section">

            <div className="section-heading">

              <span>
                FORECAST
              </span>

              <h2>
                7-Day Outlook
              </h2>

              <p>
                Weather forecast for {location.city}
              </p>

            </div>


            <div className="forecast-grid">

              {forecast.daily.map(
                (day, index) => (

                <div
                  className={
                    "forecast-card " +
                    (index === 0 ? "today" : "")
                  }
                  key={day.date}
                >

                  <div className="forecast-day">
                    {formatDay(
                      day.date,
                      index
                    )}
                  </div>


                  <div className="forecast-icon">
                    {getWeatherIcon(
                      day.condition
                    )}
                  </div>


                  <div className="forecast-condition">
                    {day.condition}
                  </div>


                  <div className="forecast-temp">

                    <strong>
                      {day.temperature_max}°
                    </strong>

                    <span>
                      {day.temperature_min}°
                    </span>

                  </div>


                  <div className="forecast-rain">
                    🌧️ {day.rain_probability}%
                  </div>

                </div>

              ))}

            </div>

          </section>

        )}


        <footer>

          <div>
            🌦️ <strong>WeatherGPT</strong>
          </div>

          <p>
            Weather data powered by Open-Meteo
          </p>

          <small>
            Weather information is provided for
            informational purposes.
          </small>

        </footer>

      </main>

    </div>
  );
}

export default App;
