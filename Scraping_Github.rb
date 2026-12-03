require "httparty"
require "json"
require "csv"

repositorios = [
  "langchain-ai/langchain",
  "langchain-ai/langgraph",
  "crewAIInc/crewAI",
  "microsoft/autogen",
  "run-llama/llama_index",
  "huggingface/smolagents",
  "pydantic/pydantic-ai",
  "openai/openai-agents-python",
  "google/adk-python",
  "mastra-ai/mastra"
]

HEADERS = {
  "User-Agent" => "GithubScraping - LP",
  "Accept" => "application/vnd.github+json"
}

# Petición segura: si GitHub responde 403 o 429 por límite sin token, espera y reintenta
def peticion_segura(url)
  intentos = 0
  loop do
    resp = HTTParty.get(url, headers: HEADERS)

    if resp.code == 200
      return resp
    elsif resp.code == 403 || resp.code == 429
      intentos += 1
      # GitHub manda la hora exacta del reinicio en X-RateLimit-Reset (segundos Unix)
      reset_timestamp = resp.headers["x-ratelimit-reset"]&.to_i
      espera = if reset_timestamp && reset_timestamp > Time.now.to_i
                 (reset_timestamp - Time.now.to_i) + 3
               else
                 65
               end

      # Evitamos esperas gigantes si el reinicio es muy largo y superamos 2 reintentos
      if intentos > 2 || espera > 300
        puts "  ⚠ Límite sin token alcanzado (código #{resp.code}). Se guardará nil en este campo."
        return nil
      end

      puts "  ⏳ Límite de peticiones sin token. Esperando #{espera}s (intento #{intentos})..."
      sleep(espera)
    else
      puts "  ✖ Error HTTP #{resp.code} en #{url}"
      return nil
    end
  end
end

# Obtiene el total de contribuidores usando la cabecera Link de paginación (1 sola petición)
def obtener_total_contribuidores(repo)
  url = "https://api.github.com/repos/#{repo}/contributors?per_page=1&anon=true"
  resp = peticion_segura(url)
  return nil unless resp

  datos = JSON.parse(resp.body)
  return 0 unless datos.is_a?(Array) && !datos.empty?

  link_header = resp.headers["link"]
  if link_header && (match = link_header.match(/page=(\d+)>; rel="last"/))
    return match[1].to_i
  end

  datos.length
end

# Cuenta issues abiertos o cerrados (excluyendo PRs) en 1 sola consulta con Search API
# Nota: Search API de GitHub tiene su propio límite (más bajo sin token), por eso pausamos entre consultas
def contar_issues_rapido(repo, estado)
  # is:issue excluye pull requests; is:open o is:closed filtra por estado
  query = "repo:#{repo}+is:issue+is:#{estado}"
  url = "https://api.github.com/search/issues?q=#{query}&per_page=1"
  resp = peticion_segura(url)
  return nil unless resp

  datos = JSON.parse(resp.body)
  datos["total_count"]
end

CSV.open("github.csv", "w") do |csv|
  csv << [
    "repositorio",
    "estrellas",
    "forks",
    "contribuidores",
    "issues_abiertos",
    "issues_cerrados",
    "lenguaje_principal",
    "fecha_creacion"
  ]

  repositorios.each_with_index do |repo, idx|
    puts "[#{idx + 1}/#{repositorios.length}] Consultando #{repo}..."

    resp_repo = peticion_segura("https://api.github.com/repos/#{repo}")
    unless resp_repo
      csv << [repo, nil, nil, nil, nil, nil, nil, nil]
      next
    end

    info = JSON.parse(resp_repo.body)
    estrellas = info["stargazers_count"]
    forks = info["forks_count"]
    lenguaje = info["language"] || "No especificado"
    fecha_creacion = info["created_at"]

    sleep(2)
    contribuidores = obtener_total_contribuidores(repo)

    sleep(3)
    issues_abiertos = contar_issues_rapido(repo, "open")

    sleep(3)
    issues_cerrados = contar_issues_rapido(repo, "closed")

    csv << [
      repo,
      estrellas,
      forks,
      contribuidores,
      issues_abiertos,
      issues_cerrados,
      lenguaje,
      fecha_creacion
    ]

    puts "  ✔ Guardado: #{repo} (⭐ #{estrellas} | 🍴 #{forks} | Issues abiertos: #{issues_abiertos} | cerrados: #{issues_cerrados})"
    sleep(3)
  end
end

puts "Listo. Revisa github.csv"