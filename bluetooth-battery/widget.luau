--!nonstrict
local pending = false
local function render(data)
    local devices = data.devices or {}
    barWidget.setVisible(#devices > 0)
    if #devices == 0 then return end
    local items = {}
    local lines = {}
    for _, d in ipairs(devices) do
        if d.image then
            table.insert(items, ui.image({path = d.image, width = 26, height = 26}))
        end
        table.insert(lines, d.name .. " · " .. tostring(d.battery) .. "%")
    end
    local container = barWidget.isVertical() and ui.column or ui.row
    barWidget.render(container({gap = 5, align = "center",
        tooltip = #lines > 0 and table.concat(lines, "\n") or (data.error or "Pil bildiren bağlı cihaz yok")}, items))
end
function update()
    noctalia.setUpdateInterval(30000)
    render(noctalia.state.get("devices") or {})
    if pending then return end
    local dir = noctalia.pluginDataDir()
    if not dir then return end
    pending = true
    local accepted = noctalia.runAsync({"/usr/bin/python3", noctalia.pluginDir() .. "/read_bluetooth.py", dir .. "/icons"}, function(result)
        pending = false
        local ok, data = pcall(noctalia.json.decode, result.stdout or "")
        if not ok or type(data) ~= "table" then data = {devices = {}, error = "Bluetooth bilgisi alınamadı"} end
        noctalia.state.set("devices", data)
        render(data)
    end, 60000)
    if not accepted then pending = false end
end
function onClick()
    noctalia.togglePanel("eart123/bluetooth-battery:details")
end
