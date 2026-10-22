#include <boost/asio.hpp>
#include <atomic>
#include <cstdlib>
#include <iostream>
#include <memory>
#include <thread>
#include <boost/asio/thread_pool.hpp>
#include <boost/asio/post.hpp>
#include <string>
using boost::asio::ip::tcp;
std::atomic<unsigned long long> requests{0};
std::atomic<unsigned long long> errors{0};
void serve(tcp::socket socket) {
  try {
    boost::asio::streambuf buffer;
    boost::asio::read_until(socket, buffer, "\r\n\r\n");
    std::istream input(&buffer);
    std::string method, path, version;
    input >> method >> path >> version;
    ++requests;
    std::string body, content_type="application/json";
    if (path == "/healthz") body = "{\"status\":\"ok\"}";
    else if (path == "/metrics") {
      content_type="text/plain; version=0.0.4";
      body="# HELP azurescale_http_requests_total HTTP requests handled\n# TYPE azurescale_http_requests_total counter\nazurescale_http_requests_total " + std::to_string(requests.load()) + "\n# HELP azurescale_http_errors_total HTTP errors\n# TYPE azurescale_http_errors_total counter\nazurescale_http_errors_total " + std::to_string(errors.load()) + "\n";
    } else if (path == "/") body = "{\"service\":\"azurescale-api\",\"version\":\"0.1.0\"}";
    else { ++errors; body = "{\"error\":\"not_found\"}"; }
    const std::string status = (path=="/" || path=="/healthz" || path=="/metrics") ? "200 OK" : "404 Not Found";
    std::string response="HTTP/1.1 " + status + "\r\nContent-Type: " + content_type + "\r\nContent-Length: " + std::to_string(body.size()) + "\r\nConnection: close\r\n\r\n" + body;
    boost::asio::write(socket, boost::asio::buffer(response));
  } catch (const std::exception& e) { std::cerr << "request error: " << e.what() << '\n'; }
}
int main() {
  try {
    boost::asio::io_context io;
    tcp::acceptor acceptor(io, tcp::endpoint(tcp::v4(), 8080));
    std::cout << "AzureScale API listening on :8080\n";
    boost::asio::thread_pool pool(std::max(2u, std::thread::hardware_concurrency()));
    for (;;) { tcp::socket socket(io); acceptor.accept(socket); boost::asio::post(pool, [s = std::move(socket)]() mutable { serve(std::move(s)); }); }
  } catch (const std::exception& e) { std::cerr << e.what() << '\n'; return 1; }
}
