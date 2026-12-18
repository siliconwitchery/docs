# Writes a plain Markdown copy of each page beside its HTML in the built site, and lists them in /llms.txt
#
#   bundle exec ruby _scripts/agent_markdown.rb _site

require "rexml/document"
require "yaml"

site_directory = ARGV.fetch(0)
config = YAML.safe_load_file("_config.yml")
site_url = config.fetch("url")
index = ["# #{config.fetch("title")}", "", "> #{config.fetch("description")}", "", "## Pages", ""]

["index.md", *Dir["pages/**/*.md"].sort].each do |source|
  front_matter, body = File.read(source).match(/\A---\n(.*?)\n---\n(.*)\z/m)&.captures
  raise "#{source}: no front matter" if front_matter.nil?

  page = YAML.safe_load(front_matter)
  next if page["redirect_to"]

  # Diagrams become the text of their titles
  body = body.gsub(/\{[%{].*?[%}]\}/m) do |liquid|
    diagram = liquid.match(/\A\{%\s*include\s+(diagrams\/[\w-]+\.svg)\s*%\}\z/)
    raise "#{source}: #{liquid} has no plain Markdown form" if diagram.nil?

    title = REXML::Document.new(File.read("_includes/#{diagram[1]}")).elements["//title"]&.text
    raise "#{source}: _includes/#{diagram[1]} has no title" if title.nil?

    title.split.join(" ")
  end

  # Callouts become bold labels, and the table of contents goes
  lines = body.lines(chomp: true)
  unwrapped = []
  in_code = false
  at = 0

  while at < lines.length
    line = lines[at]
    at += 1
    fence = line.lstrip.start_with?("```")
    in_code = !in_code if fence

    if in_code || fence
      unwrapped << line
      next
    end

    if line.strip == "1. TOC" && lines[at]&.strip == "{:toc}"
      at += 1
      unwrapped.pop while unwrapped.last&.strip&.empty? || unwrapped.last&.strip&.start_with?("{:")
      unwrapped.pop if unwrapped.last&.start_with?("#")
      unwrapped.pop while unwrapped.last&.strip&.empty?
      unwrapped.pop if unwrapped.last&.strip == "---"
      next
    end

    callout = line.strip.match(/\A\{:\s*\.(note-title|note|warning)\s*\}\z/)

    if callout.nil?
      unwrapped << line
      next
    end

    at += 1 while lines[at]&.strip&.empty?
    block = []

    if lines[at]&.lstrip&.start_with?(">")
      while lines[at]&.lstrip&.start_with?(">")
        block << lines[at].sub(/\A\s*> ?/, "")
        at += 1
      end
    else
      while lines[at] && !lines[at].strip.empty?
        block << lines[at]
        at += 1
      end
    end

    block.shift while block.first&.strip&.empty?

    if callout[1] == "note-title"
      title = block.shift.strip
      block.shift while block.first&.strip&.empty?
      unwrapped.push("**#{title}**", "", *block)
    else
      label = callout[1] == "note" ? "Note" : "Warning"
      unwrapped.push("**#{label}:** #{block.shift}", *block)
    end
  end

  # Kramdown attributes go, and links leave the site's root
  plain = []
  in_code = false

  unwrapped.each do |line|
    fence = line.lstrip.start_with?("```")
    in_code = !in_code if fence

    if in_code || fence
      plain << line
      next
    end

    stripped = line.gsub(/\{:[^}]*\}/, "")
    next if stripped.strip.empty? && !line.strip.empty?

    plain << stripped.gsub("](/", "](#{site_url}/")
  end

  path = source == "index.md" ? "index.md" : source
  File.write(File.join(site_directory, path), plain.join("\n").gsub(/\n{3,}/, "\n\n").strip + "\n")
  index << "- [#{page.fetch("title")}](#{site_url}/#{path}): #{page.fetch("description")}"
end

File.write(File.join(site_directory, "llms.txt"), index.join("\n") + "\n")
