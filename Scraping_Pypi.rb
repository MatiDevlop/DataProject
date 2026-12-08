
require "httparty"
require "json"
require "csv"
require "date"

PAQUETES = [
  "langchain",
  "langgraph",
  "crewai",
  "autogen-agentchat",
  "llama-index",
  "smolagents",
  "pydantic-ai",
  "openai-agents",
  "google-adk"
]

HEADERS = {
  "User-Agent" => "DataProject-ESPOL",
  "Accept" => "application/json"
}

def consultar_api(url)
  3.times do |intento|
    begin
      respuesta = HTTParty.get(
        url,
        headers: HEADERS,
        timeout: 60
      )

      if respuesta.code == 200
        return JSON.parse(respuesta.body)
      end

      puts "Error HTTP: #{respuesta.code}"

      unless [429, 500, 502, 503, 504].include?(respuesta.code)
        return nil
      end

      espera = respuesta.headers["retry-after"].to_i
      espera = 10 * (intento + 1) if espera <= 0

    rescue StandardError => e
      puts "Error de conexion: #{e.message}"
      espera = 10 * (intento + 1)
    end

    if intento < 2
      puts "Reintentando en #{espera} segundos..."
      sleep(espera)
    end
  end

  nil
end

def obtener_licencia(info)
  expresion = info["license_expression"].to_s.strip
  return expresion unless expresion.empty?

  clasificadores = info["classifiers"] || []

  licencias = clasificadores.select do |clasificador|
    clasificador.start_with?("License ::")
  end

  unless licencias.empty?
    return licencias.map do |licencia|
      licencia.split(" :: ").last
    end.uniq.join("; ")
  end

  licencia = info["license"].to_s.strip

  return "No especificada" if licencia.empty?
  return "MIT" if licencia.match?(/\bMIT\b/i)
  return "Apache-2.0" if licencia.match?(/Apache.*2\.0/im)

  licencia.gsub(/\s+/, " ")
end

# Obtener las fechas de publicacion
def obtener_versiones(datos)
  versiones = []

  (datos["releases"] || {}).each do |version, archivos|
    fechas = archivos.map do |archivo|
      archivo["upload_time_iso_8601"]
    end.compact

    unless fechas.empty?
      versiones << {
        version: version,
        fecha: fechas.min
      }
    end
  end

  versiones.sort_by { |v| v[:fecha] }
end

# Arreglos para almacenar los resultados
resultados = []
historial_versiones = []
historial_descargas = []

fecha_actual = Date.today

mes_actual = Date.new(fecha_actual.year, fecha_actual.month, 1)
fecha_inicio = mes_actual << 6
fecha_fin = mes_actual - 1

meses = (0...6).map do |i|
  (fecha_inicio >> i).strftime("%Y-%m")
end

PAQUETES.each do |paquete|

  puts "\n================================"
  puts "Consultando: #{paquete}"
  puts "================================"

  # Informacion general de PyPI
  url_pypi = "https://pypi.org/pypi/#{paquete}/json"
  datos = consultar_api(url_pypi)

  info = datos ? datos["info"] : {}
  versiones = datos ? obtener_versiones(datos) : []

  nombre = info["name"] || paquete
  version_actual = info["version"]
  licencia = obtener_licencia(info)

  total_versiones = datos ? datos["releases"].length : nil

  primera_publicacion = versiones.first&.dig(:fecha)
  ultima_publicacion = versiones.last&.dig(:fecha)

  versiones_seis_meses = 0

  # Guardar historial de versiones
  versiones.each do |version|
    fecha = Date.parse(version[:fecha])

    historial_versiones << [
      paquete,
      version[:version],
      version[:fecha]
    ]

    if fecha >= fecha_inicio && fecha <= fecha_fin
      versiones_seis_meses += 1
    end
  end

  # Descargas recientes
  sleep(2)

  url_stats = "https://pypistats.org/api/packages/#{paquete}/recent"
  estadisticas = consultar_api(url_stats)

  descargas = estadisticas ? estadisticas["data"] : {}

  descargas_dia = descargas["last_day"]
  descargas_semana = descargas["last_week"]
  descargas_mes = descargas["last_month"]

  # Historial de descargas
  sleep(2)

  url_historial = "https://pypistats.org/api/packages/#{paquete}/overall"
  historico = consultar_api(url_historial)

  descargas_por_mes = Hash.new(0)
  dias_por_mes = Hash.new { |hash, clave| hash[clave] = [] }

  if historico
    historico["data"].each do |registro|

      # Excluir descargas realizadas mediante mirrors
      next unless registro["category"] == "without_mirrors"

      fecha = Date.parse(registro["date"])

      next if fecha < fecha_inicio
      next if fecha > fecha_fin

      mes = fecha.strftime("%Y-%m")

      descargas_por_mes[mes] += registro["downloads"]
      dias_por_mes[mes] << fecha
    end
  end

  meses.each do |mes|

    anio, numero_mes = mes.split("-").map(&:to_i)
    dias_esperados = Date.new(anio, numero_mes, -1).day
    dias_disponibles = dias_por_mes[mes].uniq.length

    if dias_disponibles == 0
      estado = "Sin datos"
      cantidad = nil
    elsif dias_disponibles < dias_esperados
      estado = "Parcial"
      cantidad = descargas_por_mes[mes]
    else
      estado = "Completo"
      cantidad = descargas_por_mes[mes]
    end

    historial_descargas << [
      paquete,
      mes,
      cantidad,
      dias_disponibles,
      dias_esperados,
      estado
    ]
  end

  # Mostrar resultaos en la terminal
  puts "Paquete: #{nombre}"
  puts "Version actual: #{version_actual}"
  puts "Total de versiones: #{total_versiones}"
  puts "Licencia: #{licencia}"
  puts "Primera publicacion: #{primera_publicacion}"
  puts "Ultima publicacion: #{ultima_publicacion}"
  puts "Versiones con fecha: #{versiones.length}"
  puts "Versiones en seis meses: #{datos ? versiones_seis_meses : 'Sin datos'}"

  puts "Descargas diarias: #{descargas_dia || 'Sin datos'}"
  puts "Descargas semanales: #{descargas_semana || 'Sin datos'}"
  puts "Descargas ultimos 30 dias: #{descargas_mes || 'Sin datos'}"

  puts "\nHistorial mensual:"

  meses.each do |mes|
    dias = dias_por_mes[mes].uniq.length

    if dias > 0
      puts "#{mes}: #{descargas_por_mes[mes]} descargas (#{dias} dias)"
    else
      puts "#{mes}: Sin datos"
    end
  end

  # Almacenar informacion general
  resultados << [
    paquete,
    nombre,
    version_actual,
    licencia,
    total_versiones,
    datos ? versiones.length : nil,
    datos ? versiones_seis_meses : nil,
    primera_publicacion,
    ultima_publicacion,
    descargas_dia,
    descargas_semana,
    descargas_mes,
    fecha_actual.to_s
  ]

  sleep(2)
end

# Generar archivo principal
CSV.open("pypi.csv", "w") do |csv|

  csv << [
    "paquete",
    "nombre",
    "version_actual",
    "licencia",
    "total_versiones",
    "versiones_con_fecha",
    "versiones_ultimos_seis_meses",
    "primera_publicacion",
    "ultima_publicacion",
    "descargas_diarias",
    "descargas_semanales",
    "descargas_ultimos_30_dias",
    "fecha_extraccion"
  ]

  resultados.each do |fila|
    csv << fila
  end
end

# Generar historial de versiones
CSV.open("pypi_versiones.csv", "w") do |csv|

  csv << [
    "paquete",
    "version",
    "fecha_publicacion"
  ]

  historial_versiones.each do |fila|
    csv << fila
  end
end

# Generar historial mensual de descargas
CSV.open("pypi_descargas.csv", "w") do |csv|

  csv << [
    "paquete",
    "mes",
    "descargas",
    "dias_disponibles",
    "dias_esperados",
    "estado"
  ]

  historial_descargas.each do |fila|
    csv << fila
  end
end


puts "\n================================"
puts "EXTRACCION FINALIZADA"
puts "================================"

puts "Frameworks procesados: #{resultados.length}"
puts "Versiones registradas: #{historial_versiones.length}"
puts "Registros mensuales: #{historial_descargas.length}"

puts "\nArchivos generados:"
puts "- pypi.csv"
puts "- pypi_versiones.csv"
puts "- pypi_descargas.csv"
