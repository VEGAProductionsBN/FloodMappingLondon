<?php
/**
 * UK Flood Risk Heat Map API
 * Serves heat map data for interactive visualization
 */

header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, POST, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type');

// Handle preflight requests
if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    exit(0);
}

// Function to load heat map data
function loadHeatMapData() {
    $dataFile = 'heatmap_data.json';
    
    if (!file_exists($dataFile)) {
        throw new Exception('Heat map data not found. Please run heatmap_generator.py first.');
    }
    
    $jsonData = file_get_contents($dataFile);
    $data = json_decode($jsonData, true);
    
    if (!$data) {
        throw new Exception('Invalid heat map data format.');
    }
    
    return $data;
}

// Function to filter data based on parameters
function filterHeatMapData($data, $filters = []) {
    $regions = $data['data'];
    
    // Apply filters
    if (isset($filters['risk_type'])) {
        $riskType = $filters['risk_type'];
        foreach ($regions as &$region) {
            $region['current_risk'] = $region['risk_factors'][$riskType];
        }
    }
    
    if (isset($filters['threshold'])) {
        $threshold = floatval($filters['threshold']) / 100;
        $regions = array_filter($regions, function($region) use ($threshold, $filters) {
            $riskType = $filters['risk_type'] ?? 'overall';
            return $region['risk_factors'][$riskType] >= $threshold;
        });
    }
    
    if (isset($filters['time_window'])) {
        // For now, we'll use the existing data
        // In a real implementation, you'd filter based on time
    }
    
    return array_values($regions);
}

// Function to calculate statistics
function calculateStatistics($regions, $riskType = 'overall') {
    $total = count($regions);
    if ($total === 0) {
        return [
            'total_regions' => 0,
            'high_risk_regions' => 0,
            'medium_risk_regions' => 0,
            'low_risk_regions' => 0,
            'average_risk' => 0,
            'high_risk_percentage' => 0
        ];
    }
    
    $highRisk = 0;
    $mediumRisk = 0;
    $lowRisk = 0;
    $totalRisk = 0;
    
    foreach ($regions as $region) {
        $risk = $region['risk_factors'][$riskType];
        $totalRisk += $risk;
        
        if ($risk >= 0.7) {
            $highRisk++;
        } elseif ($risk >= 0.3) {
            $mediumRisk++;
        } else {
            $lowRisk++;
        }
    }
    
    return [
        'total_regions' => $total,
        'high_risk_regions' => $highRisk,
        'medium_risk_regions' => $mediumRisk,
        'low_risk_regions' => $lowRisk,
        'average_risk' => round($totalRisk / $total, 3),
        'high_risk_percentage' => round(($highRisk / $total) * 100, 1)
    ];
}

// Main API logic
try {
    $method = $_SERVER['REQUEST_METHOD'];

    if ($method === 'GET') {
        // Get query parameters
        $filters = [
            'risk_type' => $_GET['risk_type'] ?? 'overall',
            'threshold' => $_GET['threshold'] ?? null,
            'time_window' => $_GET['time_window'] ?? null
        ];

        // Load and filter data
        $data = loadHeatMapData();
        $filteredRegions = filterHeatMapData($data, $filters);
        $statistics = calculateStatistics($filteredRegions, $filters['risk_type']);

        $response = [
            'status' => 'success',
            'timestamp' => date('Y-m-d H:i:s'),
            'filters' => $filters,
            'data' => $filteredRegions,
            'statistics' => $statistics,
            'metadata' => [
                'total_available_regions' => count($data['data']),
                'filtered_regions' => count($filteredRegions),
                'data_generated' => $data['timestamp']
            ]
        ];
        http_response_code(200);

    } elseif ($method === 'POST') {
        // Handle POST requests for generating new data
        $input = json_decode(file_get_contents('php://input'), true);

        if (isset($input['action']) && $input['action'] === 'generate_new_data') {
            // In a real implementation, you might trigger the Python script
            // For now, we'll just reload the existing data
            $data = loadHeatMapData();

            $response = [
                'status' => 'success',
                'message' => 'Heat map data refreshed',
                'timestamp' => date('Y-m-d H:i:s'),
                'data' => $data['data'],
                'statistics' => $data['statistics']
            ];
            http_response_code(200);
        } else {
            http_response_code(400);
            throw new Exception('Invalid POST request. To refresh data, set {"action": "generate_new_data"} in the request body.');
        }

    } else {
        http_response_code(405);
        throw new Exception('Method not allowed. Only GET and POST are supported.');
    }

} catch (Exception $e) {
    // Always return CORS headers on error
    header('Access-Control-Allow-Origin: *');
    header('Access-Control-Allow-Methods: GET, POST, OPTIONS');
    header('Access-Control-Allow-Headers: Content-Type');
    $response = [
        'status' => 'error',
        'timestamp' => date('Y-m-d H:i:s'),
        'message' => $e->getMessage()
    ];
}

// Return JSON response
echo json_encode($response, JSON_PRETTY_PRINT);
?>
