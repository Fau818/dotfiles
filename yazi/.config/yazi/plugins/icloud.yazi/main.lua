--- @since 26.8.15
-- Keeps yazi from downloading iCloud files: reading a cloud-only file downloads it, so none get read.
--   fetch  `stat` the batch once; cloud-only files get the mime `cloud/only`, which no preloader or `file(1)`
--          takes and only `peek` below previews; mime-ext names the rest
--   peek   say the file is in iCloud only, without reading it

local DATALESS = 0x40000000 -- `SF_DATALESS` in `st_flags`: the content is in the cloud only

local M = {}

function M:fetch(job)
	return ya.co(function()
		local paths = {}
		for i, file in ipairs(job.files) do
			paths[i] = tostring(file.path)
		end

		-- NOTE: BSD `stat` by its full path; a GNU `stat` earlier in PATH reads `-f` differently.
		local flags, output = {}, Command("/usr/bin/stat"):arg({ "-f", "%Xf %N", "--" }):arg(paths):output()
		for hex, path in (output and output.stdout or ""):gmatch("(%x+) ([^\n]+)") do
			flags[path] = tonumber(hex, 16)
		end

		local updates, rest = {}, {}
		for i, file in ipairs(job.files) do
			if (flags[paths[i]] or 0) & DATALESS == 0 then
				rest[#rest + 1] = file
			elseif coroutine.yield(file, { "cloud/only" }) then
				updates[file.url] = "cloud/only"
			end
		end
		if next(updates) then
			ya.emit("update_mimes", { updates = updates })
		end

		-- Hand the rest to mime-ext, the way it hands the files it doesn't know to `file(1)`
		if #rest > 0 then
			local step = require("mime-ext.local"):fetch(ya.dict_merge(job, { files = rest }))
			local file, result = step()
			while file do
				file, result = step(coroutine.yield(file, result))
			end
		end
	end)
end

function M:peek(job)
	local lines = {
		ui.Line("In iCloud only, not downloaded"),
		ui.Line(""),
		ui.Line(string.format("%s; opening it downloads it.", ya.readable_size(job.file.cha.len))),
	}
	ya.preview_widget(job, ui.Text(lines):area(job.area):wrap(ui.Wrap.YES))
end

function M:seek() end

return M
