--!nonstrict
local function render()
    local data = noctalia.state.get("devices") or {}
    local rows = {ui.label({text = "Bluetooth batteries", fontWeight = "bold", color = "primary"})}
    for _, d in ipairs(data.devices or {}) do
        table.insert(rows, ui.label({text = d.name .. " · " .. tostring(d.battery) .. "%",
            color = d.battery <= 20 and "error" or "secondary"}))
    end
    if #(data.devices or {}) == 0 then
        table.insert(rows, ui.label({text = data.error or "No connected devices reporting a battery"}))
    end
    panel.render(ui.scroll({flexGrow = 1}, {ui.column({padding = 16, gap = 8}, rows)}))
end
function onOpen() render() end
function update()
    noctalia.setUpdateInterval(5000)
    render()
end
